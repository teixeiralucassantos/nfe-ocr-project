from __future__ import annotations

import re
from datetime import date, datetime
from decimal import Decimal, InvalidOperation
from typing import Any, Tuple


def normalize_cnpj(value: Any) -> str | None:
    if value is None:
        return None
    digits = re.sub(r"\D", "", str(value))
    return digits if digits else None


def is_valid_cnpj(cnpj: str | None) -> bool:
    if not cnpj:
        return False

    cnpj = normalize_cnpj(cnpj)
    if not cnpj or len(cnpj) != 14:
        return False

    if cnpj == cnpj[0] * 14:
        return False

    def calc_digit(base: str, weights: list[int]) -> str:
        total = sum(int(d) * w for d, w in zip(base, weights))
        remainder = total % 11
        digit = "0" if remainder < 2 else str(11 - remainder)
        return digit

    base = cnpj[:12]
    d1 = calc_digit(base, [5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2])
    d2 = calc_digit(base + d1, [6, 5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2])

    return cnpj.endswith(d1 + d2)


def parse_float(value: Any) -> float | None:
    if value is None or value == "":
        return None

    if isinstance(value, (int, float)):
        return float(value)

    text = str(value).strip()
    text = text.replace("R$", "").replace(" ", "")

    if "," in text and "." in text:
        if text.rfind(",") > text.rfind("."):
            text = text.replace(".", "").replace(",", ".")
        else:
            text = text.replace(",", "")
    elif "," in text:
        text = text.replace(".", "").replace(",", ".")

    try:
        return float(Decimal(text))
    except (InvalidOperation, ValueError):
        return None


def parse_date(value: Any) -> date | None:
    if value is None or value == "":
        return None

    if isinstance(value, datetime):
        return value.date()

    if isinstance(value, date):
        return value

    text = str(value).strip()

    for fmt in ("%Y-%m-%d", "%Y-%m-%dT%H:%M:%S%z", "%Y-%m-%dT%H:%M:%S", "%d/%m/%Y"):
        try:
            parsed = datetime.strptime(text, fmt)
            return parsed.date()
        except ValueError:
            pass

    try:
        return datetime.fromisoformat(text.replace("Z", "+00:00")).date()
    except ValueError:
        return None


def parse_datetime(value: Any) -> datetime | None:
    if value is None or value == "":
        return None

    if isinstance(value, datetime):
        return value

    text = str(value).strip()

    try:
        return datetime.fromisoformat(text.replace("Z", "+00:00"))
    except ValueError:
        pass

    for fmt in ("%Y-%m-%dT%H:%M:%S%z", "%Y-%m-%dT%H:%M:%S", "%Y-%m-%d"):
        try:
            parsed = datetime.strptime(text, fmt)
            return parsed
        except ValueError:
            pass

    try:
        return datetime.strptime(text, "%d/%m/%Y")
    except ValueError:
        return None


def normalize_record(record: dict[str, Any]) -> dict[str, Any]:
    normalized = dict(record)

    for key in [
        "cnpj_emitente",
        "cnpj_destinatario",
    ]:
        normalized[key] = normalize_cnpj(normalized.get(key))

    for key in [
        "valor_total",
        "valor_servicos",
        "valor_iss",
        "valor_pago",
        "valor_duplicata",
    ]:
        normalized[key] = parse_float(normalized.get(key))

    for key in [
        "data_emissao",
        "vencimento_duplicata",
    ]:
        normalized[key] = parse_date(normalized.get(key))

    for key in [
        "data_recebimento",
        "data_processamento",
    ]:
        normalized[key] = parse_datetime(normalized.get(key))

    if normalized.get("status_autorizacao") is not None:
        normalized["status_autorizacao"] = str(normalized["status_autorizacao"]).strip()

    if normalized.get("motivo_status") is not None:
        normalized["motivo_status"] = str(normalized["motivo_status"]).strip()

    if normalized.get("chave_da_nfe") is not None:
        normalized["chave_da_nfe"] = re.sub(r"\D", "", str(normalized["chave_da_nfe"]))

    if normalized.get("numero_nf") is not None:
        normalized["numero_nf"] = str(normalized["numero_nf"]).strip()

    return normalized


def validate_record(record: dict[str, Any]) -> Tuple[dict[str, Any], list[str]]:
    normalized = normalize_record(record)
    errors: list[str] = []

    if normalized.get("cnpj_emitente") and not is_valid_cnpj(normalized["cnpj_emitente"]):
        errors.append("CNPJ do emitente inválido")

    if normalized.get("cnpj_destinatario") and not is_valid_cnpj(normalized["cnpj_destinatario"]):
        errors.append("CNPJ do destinatário inválido")

    if normalized.get("valor_total") is not None and normalized["valor_total"] < 0:
        errors.append("Valor total menor que zero")

    if normalized.get("chave_da_nfe") and len(normalized["chave_da_nfe"]) != 44:
        errors.append("Chave da NF-e fora do tamanho esperado")

    if normalized.get("data_emissao") is None:
        errors.append("Data de emissão ausente ou inválida")

    if not normalized.get("arquivo_origem"):
        errors.append("Arquivo de origem ausente")

    if not normalized.get("tipo_entrada"):
        errors.append("Tipo de entrada ausente")

    normalized["validacao_erros"] = " | ".join(errors) if errors else None
    return normalized, errors