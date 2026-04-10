from __future__ import annotations

import re
from datetime import datetime
from typing import Any

from etl.validation.validate_fields import normalize_record

CNPJ_REGEX = re.compile(r"\b\d{2}\.?\d{3}\.?\d{3}/?\d{4}-?\d{2}\b")
CNPJ_DIGITS_REGEX = re.compile(r"\b\d{14}\b")
MONEY_REGEX = re.compile(r"(?:R\$\s*)?(\d{1,3}(?:\.\d{3})*(?:,\d{2})|\d+(?:\.\d{2})?)")
DATE_REGEX = re.compile(r"\b(\d{2}/\d{2}/\d{4}|\d{4}-\d{2}-\d{2})\b")
KEY_REGEX = re.compile(r"\b\d{44}\b")
NFE_NUMBER_REGEX = re.compile(r"\bn[ºo]?\s*[:\-]?\s*(\d{1,20})\b", re.IGNORECASE)


def _normalize_money(value: str | None) -> float | None:
    if not value:
        return None
    value = value.replace(".", "").replace(",", ".")
    try:
        return float(value)
    except ValueError:
        return None


def _first_match(pattern: re.Pattern[str], text: str) -> str | None:
    match = pattern.search(text)
    return match.group(1) if match and match.groups() else (match.group(0) if match else None)


def _find_label_value(text: str, labels: list[str]) -> str | None:
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    lower_lines = [line.lower() for line in lines]

    for idx, line in enumerate(lower_lines):
        for label in labels:
            if label in line:
                for candidate in lines[idx:idx + 4]:
                    m = CNPJ_REGEX.search(candidate) or CNPJ_DIGITS_REGEX.search(candidate)
                    if m:
                        return m.group(0)
                for candidate in lines[idx:idx + 6]:
                    money = MONEY_REGEX.search(candidate)
                    if money:
                        return money.group(1)
    return None


def extract_fields_from_text(text: str, source_name: str = "ocr_text") -> dict[str, Any]:
    cnpjs = []
    for match in CNPJ_REGEX.finditer(text):
        cnpjs.append(match.group(0))
    for match in CNPJ_DIGITS_REGEX.finditer(text):
        cnpjs.append(match.group(0))

    key = _first_match(KEY_REGEX, text)
    dates = [m.group(1) for m in DATE_REGEX.finditer(text)]
    money = _first_match(MONEY_REGEX, text)
    numero_nf = _first_match(NFE_NUMBER_REGEX, text)

    record = {
        "chave_da_nfe": key,
        "numero_nf": numero_nf,
        "serie": None,
        "data_emissao": dates[0] if dates else None,
        "data_recebimento": None,
        "cnpj_emitente": cnpjs[0] if len(cnpjs) >= 1 else _find_label_value(text, ["emitente"]),
        "nome_emitente": None,
        "cnpj_destinatario": cnpjs[1] if len(cnpjs) >= 2 else _find_label_value(text, ["destinatário", "destinatario"]),
        "nome_destinatario": None,
        "valor_total": _normalize_money(money),
        "valor_servicos": None,
        "valor_iss": None,
        "valor_pago": None,
        "valor_duplicata": None,
        "status_autorizacao": None,
        "numero_protocolo": None,
        "motivo_status": None,
        "uf_emitente": None,
        "municipio_emitente": None,
        "cnae": None,
        "inscricao_estadual": None,
        "inscricao_municipal": None,
        "natureza_operacao": None,
        "vencimento_duplicata": dates[1] if len(dates) > 1 else None,
        "fatura": None,
        "observacoes_complementares": None,
        "arquivo_origem": source_name,
        "tipo_entrada": "ocr",
        "data_processamento": datetime.now().isoformat(timespec="seconds"),
        "texto_bruto": text,
    }

    normalized = normalize_record(record)
    return normalized