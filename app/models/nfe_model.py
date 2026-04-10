from __future__ import annotations

from sqlalchemy import Column, Date, DateTime, Float, Integer, String, Text

from app.db.base import Base


class NFeRecordModel(Base):
    __tablename__ = "nfe_records"

    id = Column(Integer, primary_key=True, index=True)

    chave_da_nfe = Column(String(44), index=True, nullable=True)
    numero_nf = Column(String(30), index=True, nullable=True)
    serie = Column(String(20), nullable=True)

    data_emissao = Column(Date, nullable=True)
    data_recebimento = Column(DateTime, nullable=True)
    data_processamento = Column(DateTime, nullable=True)

    cnpj_emitente = Column(String(14), index=True, nullable=True)
    nome_emitente = Column(String(255), nullable=True)
    cnpj_destinatario = Column(String(14), index=True, nullable=True)
    nome_destinatario = Column(String(255), nullable=True)

    valor_total = Column(Float, nullable=True)
    valor_servicos = Column(Float, nullable=True)
    valor_iss = Column(Float, nullable=True)
    valor_pago = Column(Float, nullable=True)
    valor_duplicata = Column(Float, nullable=True)

    status_autorizacao = Column(String(20), nullable=True)
    numero_protocolo = Column(String(40), nullable=True)
    motivo_status = Column(String(255), nullable=True)

    uf_emitente = Column(String(2), nullable=True)
    municipio_emitente = Column(String(120), nullable=True)
    cnae = Column(String(20), nullable=True)
    inscricao_estadual = Column(String(40), nullable=True)
    inscricao_municipal = Column(String(40), nullable=True)
    natureza_operacao = Column(String(255), nullable=True)

    vencimento_duplicata = Column(Date, nullable=True)
    fatura = Column(String(40), nullable=True)
    observacoes_complementares = Column(Text, nullable=True)

    arquivo_origem = Column(String(500), nullable=False)
    tipo_entrada = Column(String(20), nullable=False, default="xml")

    validacao_erros = Column(Text, nullable=True)
    texto_bruto = Column(Text, nullable=True)