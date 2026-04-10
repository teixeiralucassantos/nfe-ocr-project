from __future__ import annotations

import xml.etree.ElementTree as ET
from datetime import datetime
from pathlib import Path
from typing import Any

from etl.validation.validate_fields import normalize_record

NS = {"nfe": "http://www.portalfiscal.inf.br/nfe"}


def _text(node: ET.Element | None, path: str, default: Any = None) -> Any:
    if node is None:
        return default
    el = node.find(path, NS)
    if el is None or el.text is None:
        return default
    text = el.text.strip()
    return text if text != "" else default


def _find_first(root: ET.Element, paths: list[str]) -> ET.Element | None:
    for path in paths:
        node = root.find(path, NS)
        if node is not None:
            return node
    return None


def parse_nfe_xml_file(file_path: str | Path) -> dict[str, Any]:
    file_path = Path(file_path)
    tree = ET.parse(file_path)
    root = tree.getroot()

    inf_nfe = _find_first(root, [".//nfe:infNFe", ".//infNFe"])
    if inf_nfe is None:
        raise ValueError(f"Não foi possível localizar o nó infNFe em {file_path.name}")

    prot = _find_first(root, [".//nfe:protNFe/nfe:infProt", ".//protNFe/infProt"])

    record = {
        "chave_da_nfe": _text(prot, ".//nfe:chNFe") or (inf_nfe.get("Id") or "").replace("NFe", ""),
        "numero_nf": _text(inf_nfe, ".//nfe:ide/nfe:nNF"),
        "serie": _text(inf_nfe, ".//nfe:ide/nfe:serie"),
        "data_emissao": _text(inf_nfe, ".//nfe:ide/nfe:dhEmi"),
        "data_recebimento": _text(prot, ".//nfe:dhRecbto"),
        "cnpj_emitente": _text(inf_nfe, ".//nfe:emit/nfe:CNPJ"),
        "nome_emitente": _text(inf_nfe, ".//nfe:emit/nfe:xNome"),
        "cnpj_destinatario": _text(inf_nfe, ".//nfe:dest/nfe:CNPJ"),
        "nome_destinatario": _text(inf_nfe, ".//nfe:dest/nfe:xNome"),
        "valor_total": _text(inf_nfe, ".//nfe:total/nfe:ICMSTot/nfe:vNF"),
        "valor_servicos": _text(inf_nfe, ".//nfe:total/nfe:ISSQNtot/nfe:vServ"),
        "valor_iss": _text(inf_nfe, ".//nfe:total/nfe:ISSQNtot/nfe:vISS"),
        "valor_pago": _text(inf_nfe, ".//nfe:pag/nfe:detPag/nfe:vPag"),
        "valor_duplicata": _text(inf_nfe, ".//nfe:cobr/nfe:dup/nfe:vDup"),
        "status_autorizacao": _text(prot, ".//nfe:cStat"),
        "numero_protocolo": _text(prot, ".//nfe:nProt"),
        "motivo_status": _text(prot, ".//nfe:xMotivo"),
        "uf_emitente": _text(inf_nfe, ".//nfe:emit/nfe:enderEmit/nfe:UF"),
        "municipio_emitente": _text(inf_nfe, ".//nfe:emit/nfe:enderEmit/nfe:xMun"),
        "cnae": _text(inf_nfe, ".//nfe:emit/nfe:CNAE"),
        "inscricao_estadual": _text(inf_nfe, ".//nfe:emit/nfe:IE"),
        "inscricao_municipal": _text(inf_nfe, ".//nfe:emit/nfe:IM"),
        "natureza_operacao": _text(inf_nfe, ".//nfe:ide/nfe:natOp"),
        "vencimento_duplicata": _text(inf_nfe, ".//nfe:cobr/nfe:dup/nfe:dVenc"),
        "fatura": _text(inf_nfe, ".//nfe:cobr/nfe:fat/nfe:nFat"),
        "observacoes_complementares": _text(inf_nfe, ".//nfe:infAdic/nfe:infCpl"),
        "arquivo_origem": str(file_path),
        "tipo_entrada": "xml",
        "data_processamento": datetime.now().isoformat(timespec="seconds"),
        "texto_bruto": ET.tostring(root, encoding="unicode"),
    }

    normalized = normalize_record(record)
    return normalized


def parse_nfe_xml_string(xml_content: str, source_name: str = "xml_in_memory") -> dict[str, Any]:
    root = ET.fromstring(xml_content)

    inf_nfe = _find_first(root, [".//nfe:infNFe", ".//infNFe"])
    if inf_nfe is None:
        raise ValueError("Não foi possível localizar o nó infNFe")

    prot = _find_first(root, [".//nfe:protNFe/nfe:infProt", ".//protNFe/infProt"])

    record = {
        "chave_da_nfe": _text(prot, ".//nfe:chNFe") or (inf_nfe.get("Id") or "").replace("NFe", ""),
        "numero_nf": _text(inf_nfe, ".//nfe:ide/nfe:nNF"),
        "serie": _text(inf_nfe, ".//nfe:ide/nfe:serie"),
        "data_emissao": _text(inf_nfe, ".//nfe:ide/nfe:dhEmi"),
        "data_recebimento": _text(prot, ".//nfe:dhRecbto"),
        "cnpj_emitente": _text(inf_nfe, ".//nfe:emit/nfe:CNPJ"),
        "nome_emitente": _text(inf_nfe, ".//nfe:emit/nfe:xNome"),
        "cnpj_destinatario": _text(inf_nfe, ".//nfe:dest/nfe:CNPJ"),
        "nome_destinatario": _text(inf_nfe, ".//nfe:dest/nfe:xNome"),
        "valor_total": _text(inf_nfe, ".//nfe:total/nfe:ICMSTot/nfe:vNF"),
        "valor_servicos": _text(inf_nfe, ".//nfe:total/nfe:ISSQNtot/nfe:vServ"),
        "valor_iss": _text(inf_nfe, ".//nfe:total/nfe:ISSQNtot/nfe:vISS"),
        "valor_pago": _text(inf_nfe, ".//nfe:pag/nfe:detPag/nfe:vPag"),
        "valor_duplicata": _text(inf_nfe, ".//nfe:cobr/nfe:dup/nfe:vDup"),
        "status_autorizacao": _text(prot, ".//nfe:cStat"),
        "numero_protocolo": _text(prot, ".//nfe:nProt"),
        "motivo_status": _text(prot, ".//nfe:xMotivo"),
        "uf_emitente": _text(inf_nfe, ".//nfe:emit/nfe:enderEmit/nfe:UF"),
        "municipio_emitente": _text(inf_nfe, ".//nfe:emit/nfe:enderEmit/nfe:xMun"),
        "cnae": _text(inf_nfe, ".//nfe:emit/nfe:CNAE"),
        "inscricao_estadual": _text(inf_nfe, ".//nfe:emit/nfe:IE"),
        "inscricao_municipal": _text(inf_nfe, ".//nfe:emit/nfe:IM"),
        "natureza_operacao": _text(inf_nfe, ".//nfe:ide/nfe:natOp"),
        "vencimento_duplicata": _text(inf_nfe, ".//nfe:cobr/nfe:dup/nfe:dVenc"),
        "fatura": _text(inf_nfe, ".//nfe:cobr/nfe:fat/nfe:nFat"),
        "observacoes_complementares": _text(inf_nfe, ".//nfe:infAdic/nfe:infCpl"),
        "arquivo_origem": source_name,
        "tipo_entrada": "xml",
        "data_processamento": datetime.now().isoformat(timespec="seconds"),
        "texto_bruto": xml_content,
    }

    normalized = normalize_record(record)
    return normalized