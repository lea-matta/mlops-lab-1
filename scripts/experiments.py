"""Run Lab 2 comparisons and Lab 5 gate; save measured results."""
import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

import mlflow
from mlflow.tracking import MlflowClient

from src.food11.promote import promote


def train(lr, batch, epochs, seed=42):
    command = [sys.executable, '-m', 'src.food11.train', '--dataset', 'mini',
               '--epochs', str(epochs), '--lr', str(lr), '--batch-size', str(batch),
               '--seed', str(seed)]
    lines = []
    with subprocess.Popen(command, stdout=subprocess.PIPE, text=True) as process:
        for line in process.stdout:
            print(line, end='', flush=True)
            lines.append(line)
        if process.wait():
            raise RuntimeError('Training failed')
    run_id = ''.join(lines).rsplit('run_id=', 1)[1].split()[0]
    return MlflowClient().get_run(run_id)


def register(run):
    return str(mlflow.register_model(f'runs:/{run.info.run_id}/model', 'food11').version)


def describe(run):
    return {'run_id': run.info.run_id, 'artifact_uri': run.info.artifact_uri,
            'lr': float(run.data.params['lr']), 'batch_size': int(run.data.params['batch_size']),
            'epochs': int(run.data.params['epochs']), 'seed': int(run.data.params['seed']),
            'val_accuracy': run.data.metrics['val_accuracy'],
            'test_accuracy': run.data.metrics['test_accuracy'],
            'test_size': int(run.data.params['test_size'])}


def save_report(report, directory):
    directory.mkdir(parents=True, exist_ok=True)
    (directory / 'mlflow-observations.json').write_text(json.dumps(report, indent=2) + '\n')
    lines = ['# Observed MLflow results', '',
             '| LR | Batch | Epochs | Validation accuracy | Test accuracy | Run ID |',
             '|---:|---:|---:|---:|---:|---|']
    for row in report['runs']:
        lines.append(f"| {row['lr']} | {row['batch_size']} | {row['epochs']} | "
                     f"{row['val_accuracy']:.4%} | {row['test_accuracy']:.4%} | {row['run_id']} |")
    if 'best' in report:
        b = report['best']
        lines += ['', '## Lab 2 Questions 6–9 and Lab 3 Question 1', '',
                  f"- Best run: {b['run_id']}; validation accuracy {b['val_accuracy']:.4%}.",
                  f"- Winning learning rate: {b['lr']}; batch size: {b['batch_size']}.",
                  f"- Artifact URI: {b['artifact_uri']}.",
                  f"- Initial champion version: {report.get('champion_version', 'not registered')}."]
        same_lr = [r for r in report['runs'] if r['lr'] == .001]
        if len(same_lr) == 2:
            lines += [(f"- At LR 0.001, batch {same_lr[0]['batch_size']} achieved "
                      f"{same_lr[0]['val_accuracy']:.4%}; batch {same_lr[1]['batch_size']} "
                      f"achieved {same_lr[1]['val_accuracy']:.4%}.")]
    if report.get('gates'):
        lines += ['', '## Lab 5 Question 10 — Observed promotion decisions', '',
                  '| Candidate version | Champion before | Candidate | Champion accuracy | n | 2 SE (points) | Decision |',
                  '|---|---|---:|---:|---:|---:|---|']
        for g in report['gates']:
            lines.append(f"| {g['version']} | {g['champion_before']} | "
                         f"{float(g['candidate_accuracy']):.4%} | "
                         f"{float(g['champion_accuracy']):.4%} | {g['test_size']} | "
                         f"{100 * float(g['two_se']):.4f} | {g['decision']} |")
    (directory / 'mlflow-observations.md').write_text('\n'.join(lines) + '\n')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--epochs', type=int, default=5)
    parser.add_argument('--gate', action='store_true')
    parser.add_argument('--evidence-dir', type=Path, default=Path('evidence/cloud'))
    args = parser.parse_args()
    mlflow.set_tracking_uri(os.getenv('MLFLOW_TRACKING_URI', 'http://127.0.0.1:5000'))
    client = MlflowClient()
    report = {'runs': [], 'gates': []}
    runs = []
    for lr, batch in ((.01, 32), (.001, 32), (.0001, 32), (.001, 64)):
        run = train(lr, batch, args.epochs)
        runs.append(run)
        report['runs'].append(describe(run))
        save_report(report, args.evidence_dir)
    best = max(runs, key=lambda r: r.data.metrics['val_accuracy'])
    report['best'] = describe(best)
    version = register(best)
    client.set_registered_model_alias('food11', 'champion', version)
    report['champion_version'] = version
    save_report(report, args.evidence_dir)
    print(f'Best run {best.info.run_id}, champion version {version}', flush=True)
    if args.gate:
        for lr in (1e-6, float(best.data.params['lr'])):
            candidate = train(lr, int(best.data.params['batch_size']), args.epochs, seed=43)
            version = register(candidate)
            before = client.get_model_version_by_alias('food11', 'champion').version
            promote(client, version)
            tags = client.get_model_version('food11', version).tags
            report['gates'].append({'version': version, 'champion_before': before,
                                    'run_id': candidate.info.run_id, **tags})
            save_report(report, args.evidence_dir)


if __name__ == '__main__':
    main()
