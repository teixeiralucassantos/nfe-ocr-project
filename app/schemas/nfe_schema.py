from __future__ import annotations

from datetime import date, datetime
from typing import Any, Literal, Optional

from pydantic import BaseModel


class NFeRecordBase(BaseModel):
    chave_da_nfe: Optional[str] = None
    numero_nf: Optional[str] = None
    serie: Optional[str] = None

    data_emissao: Optional[date] = None
    data_recebimento: Optional[datetime] = None
    data_processamento: Optional[datetime] = None

    cnpj_emitente: Optional[str] = None
    nome_emitente: Optional[str] = None
    cnpj_destinatario: Optional[str] = None
    nome_destinatario: Optional[str] = None

    valor_total: Optional[float] = None
    valor_servicos: Optional[float] = None
    valor_iss: Optional[float] = None
    valor_pago: Optional[float] = None
    valor_duplicata: Optional[float] = None

    status_autorizacao: Optional[str] = None
    numero_protocolo: Optional[str] = None
    motivo_status: Optional[str] = None

    uf_emitente: Optional[str] = None
    municipio_emitente: Optional[str] = None
    cnae: Optional[str] = None
    inscricao_estadual: Optional[str] = None
    inscricao_municipal: Optional[str] = None
    natureza_operacao: Optional[str] = None

    vencimento_duplicata: Optional[date] = None
    fatura: Optional[str] = None
    observacoes_complementares: Optional[str] = None

    arquivo_origem: Optional[str] = None
    tipo_entrada: Optional[str] = None

    validacao_erros: Optional[str] = None
    texto_bruto: Optional[str] = None


class NFeRecordCreate(NFeRecordBase):
    arquivo_origem: str
    tipo_entrada: str


class NFeRecordRead(NFeRecordBase):
    id: int


class ProcessRequest(BaseModel):
    source_type: Literal["xml", "ocr", "all"] = "all"
    input_xml_dir: Optional[str] = None
    input_pdf_dir: Optional[str] = None
    input_image_dir: Optional[str] = None
    output_csv: Optional[str] = None
    persist_db: bool = True


class ProcessingResponse(BaseModel):
    total_processados: int
    total_com_erro: int
    csv_path: Optional[str] = None
    errors: list[dict[str, Any]] = []