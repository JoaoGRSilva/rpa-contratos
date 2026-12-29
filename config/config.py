"""Configuração local do robô, independente do diretório de execução."""
import os
import sys
from pathlib import Path

from dotenv import load_dotenv

ROOT = (Path(sys.executable).resolve().parent if getattr(sys, 'frozen', False)
        else Path(__file__).resolve().parents[1])
load_dotenv(ROOT / '.env', override=False, interpolate=False)


def caminho(base, nome, padrao):
    valor = os.getenv(nome) or padrao
    return (base / Path(valor).expanduser()).resolve()


BASE = caminho(ROOT, 'RPA_BASE_DIR', 'dados')
CAMINHOS = {
    'DOWNLOAD_FOLDER': 'downloads',
    'EXCEL_ESTEIRA': 'entrada/contratos.xlsx',
    'EXCEL_PLUXXE': 'modelos/modelo.xlsx',
    'EXCEL_CONTRATOS': 'saida/resultados.xlsx',
    'PLUXXE_FOLDER': 'saida/planilhas',
    'COMPILADO_FOLDER': 'saida/compilados',
    'LOG_FILE': 'logs/erros_contratos.txt',
}
CAMPOS = ('CODIGO_VENDEDOR', 'CODIGO_CLIENTE', 'TIPO_PEDIDO', 'PRODUTO')
CONFIG = {
    'URL_LOGIN': 'https://app.contraktor.com.br/contratos',
    'EMAIL': os.getenv('CONTRAKTOR_EMAIL', ''),
    'PASSWORD': os.getenv('CONTRAKTOR_PASSWORD', ''),
    **{k: os.getenv(k, '').strip() for k in CAMPOS},
    **{k: str(caminho(BASE, k, v)) for k, v in CAMINHOS.items()},
    'LOGO_PATH': str(caminho(BASE, 'LOGO_PATH', '')) if os.getenv('LOGO_PATH') else '',
    'WORK_FILE': str(BASE / 'temporarios' / 'trabalho.xlsx'),
    'DEFAULT_TIMEOUT': 60,
    'PDF_TIMEOUT': 10,
    'ATTEMPTS': 3,
}


def preparar_ambiente():
    faltam = [k for k in ('CONTRAKTOR_EMAIL', 'CONTRAKTOR_PASSWORD', *CAMPOS)
              if not os.getenv(k, '').strip()]
    if faltam:
        raise ValueError('Preencha no .env: ' + ', '.join(faltam))
    if not CONFIG['CODIGO_CLIENTE'].isdigit():
        raise ValueError('CODIGO_CLIENTE deve conter apenas dígitos.')
    for key in ('EXCEL_ESTEIRA', 'EXCEL_PLUXXE', 'LOGO_PATH'):
        if CONFIG[key] and not Path(CONFIG[key]).is_file():
            raise FileNotFoundError(f'Arquivo ausente para {key}. Confira o .env.')
    arquivos = [Path(CONFIG[k]) for k in ('EXCEL_ESTEIRA', 'EXCEL_PLUXXE',
                                          'EXCEL_CONTRATOS', 'WORK_FILE')]
    if len(set(arquivos)) != len(arquivos):
        raise ValueError('Use caminhos distintos para as planilhas.')
    for key in ('DOWNLOAD_FOLDER', 'PLUXXE_FOLDER', 'COMPILADO_FOLDER'):
        Path(CONFIG[key]).mkdir(parents=True, exist_ok=True)
    for key in ('EXCEL_CONTRATOS', 'LOG_FILE', 'WORK_FILE'):
        Path(CONFIG[key]).parent.mkdir(parents=True, exist_ok=True)
