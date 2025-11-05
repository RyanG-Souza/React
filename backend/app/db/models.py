from sqlalchemy import Column, String, Integer, ForeignKey, Date, BigInteger
from sqlalchemy.orm import relationship, declarative_base

Base = declarative_base()

# Use um valor seguro, como 255 ou o tamanho real que o campo tem no DB Firebird.
DEFAULT_STRING_LENGTH = 255


class Aluno(Base):
    __tablename__ = 'ACAD_ALUNOS'

    A000 = Column('A000', Integer, primary_key=True)
    nome = Column('A001', String(DEFAULT_STRING_LENGTH))  # ALUNO
    cpf = Column('A003', BigInteger)
    dt_nasc = Column('A004', Date)
    foto = Column('A095', String(DEFAULT_STRING_LENGTH))  # FOTO

    # Endereço
    cep = Column('A024', String(DEFAULT_STRING_LENGTH))
    rua = Column('A021', String(DEFAULT_STRING_LENGTH))
    numero = Column('A022', String(DEFAULT_STRING_LENGTH))
    bairro = Column('A025', String(DEFAULT_STRING_LENGTH))
    complemento = Column('A029', String(DEFAULT_STRING_LENGTH))
    # Chaves para Município
    codigo_municipio = Column('A023', String(
        DEFAULT_STRING_LENGTH), ForeignKey('AAC_MUNICIPIOS.CODIGO_MUNICIPIO'))
    uf_municipio = Column('A030', String(2), ForeignKey('AAC_MUNICIPIOS.UF'))

    # Contato
    tel_residencial = Column('A015', String(DEFAULT_STRING_LENGTH))
    tel_celular = Column('A017', String(DEFAULT_STRING_LENGTH))
    email = Column('A018', String(DEFAULT_STRING_LENGTH))

    # Chaves para Responsáveis (Pai e Mãe)
    ref_mae = Column('A008', Integer, ForeignKey('ACAD_RESPONSAVEIS.R000'))
    ref_pai = Column('A009', Integer, ForeignKey('ACAD_RESPONSAVEIS.R000'))

    matriculas = relationship("Matricula", back_populates="aluno")

    # Relacionamento com Responsáveis (Pai e Mãe)
    # É necessário usar 'remote_side' e 'foreign_keys' para desambiguar as duas FKs para a mesma tabela
    mae = relationship(
        "Responsavel",
        foreign_keys=[ref_mae],
        # Indica o lado "remoto" (a coluna primária/referenciada)
        remote_side='Responsavel.R000',
        primaryjoin="Aluno.ref_mae == Responsavel.R000",
        backref="filhos_mae"
    )
    pai = relationship(
        "Responsavel",
        foreign_keys=[ref_pai],
        remote_side='Responsavel.R000',
        primaryjoin="Aluno.ref_pai == Responsavel.R000",
        backref="filhos_pai"
    )

    # Relacionamento com Município
    # A relação é composta pela chave (CODIGO_MUNICIPIO, UF)
    municipio = relationship(
        "Municipio",
        primaryjoin="and_(Aluno.codigo_municipio == Municipio.codigo_municipio, Aluno.uf_municipio == Municipio.uf)",
        foreign_keys=[codigo_municipio, uf_municipio]
    )


class Turma(Base):
    __tablename__ = 'ACAD_TURMAS'

    REFERENCIAL = Column(Integer, primary_key=True)
    nome = Column('NOME', String(DEFAULT_STRING_LENGTH))  # TURMA

    # Adicionada FK para Escola
    ref_escola = Column('REF_ESCOLA', Integer, ForeignKey('ACAD_ESCOLAS.E000'))
    # Adicionada FK para Curso (necessária para o JOIN A4)
    ref_curso = Column('REF_CURSO', Integer,
                       ForeignKey('ACAD_CURSOS.REFERENCIAL'))
    periodo = Column('REF_PERIODO', Integer)  # TURMA
    escola = relationship("Escola")


class Escola(Base):
    __tablename__ = 'ACAD_ESCOLAS'

    E000 = Column('E000', Integer, primary_key=True)
    nome_escola = Column('E001', String(DEFAULT_STRING_LENGTH))  # ESCOLA


class Matricula(Base):
    __tablename__ = 'ACAD_MATRICULAS'
    referencial = Column('REFERENCIAL', Integer, primary_key=True)  # RM
    rm = Column('RM', String(DEFAULT_STRING_LENGTH))  # RM
    ref_aluno = Column('REF_ALUNO', Integer, ForeignKey('ACAD_ALUNOS.A000'))
    ref_turma = Column('REF_TURMA', Integer,
                       ForeignKey('ACAD_TURMAS.REFERENCIAL'))

    aluno = relationship("Aluno", back_populates="matriculas")
    turma = relationship("Turma")


class Responsavel(Base):
    __tablename__ = 'ACAD_RESPONSAVEIS'

    R000 = Column('R000', Integer, primary_key=True)
    nome_responsavel = Column('R001', String(
        DEFAULT_STRING_LENGTH))  # nome_pai / nome_mae
    cpf = Column('R003', String(DEFAULT_STRING_LENGTH))  # cpf_pai / cpf_mae
    telefone = Column('R005', String(
        DEFAULT_STRING_LENGTH))  # tel_pai / tel_mae


class Municipio(Base):
    __tablename__ = 'AAC_MUNICIPIOS'

    codigo_municipio = Column('CODIGO_MUNICIPIO', String(
        DEFAULT_STRING_LENGTH), primary_key=True)
    uf = Column('UF', String(2), primary_key=True)
    nome_municipio = Column('NOME_MUNICIPIO', String(DEFAULT_STRING_LENGTH))


class Parametros(Base):
    __tablename__ = 'AAC_PARAMETROS'

    valor = Column('VALOR', Integer)
    parametro = Column('PARAMETRO', String(31), primary_key=True)


class Periodos(Base):
    __tablename__ = 'ACAD_PERIODOS'

    referencial = Column('REFERENCIAL', Integer, primary_key=True)
    periodo_anterior = Column('REF_PERIODO_ANTERIOR', Integer)


class Cliente(Base):
    __tablename__ = 'AAC_CLIENTES'

    referencial = Column('REFERENCIAL', Integer, primary_key=True)
    nome = Column('NOME', String(DEFAULT_STRING_LENGTH))
    foto = Column('LOGOTIPO', String(DEFAULT_STRING_LENGTH))


class QsePontos(Base):
    __tablename__ = 'QSE_PONTOS'

    referencial = Column('REFERENCIAL', Integer, primary_key=True)
    nome = Column('NOME', String(DEFAULT_STRING_LENGTH))


class QseServidor(Base):
    __tablename__ = 'QSE_SERVIDOR'

    referencial = Column('REFERENCIAL', Integer, primary_key=True)
    nome = Column('NOME', String(DEFAULT_STRING_LENGTH))


class QseGraus(Base):
    __tablename__ = 'QSE_GRAUS'

    referencial = Column('REFERENCIAL', Integer, primary_key=True)
    nome = Column('NOME', String(DEFAULT_STRING_LENGTH))


class QseValorAluno(Base):
    __tablename__ = 'QSE_VALOR_ALUNO'

    referencial = Column('REFERENCIAL', Integer, primary_key=True)
    ref_ponto = Column('REF_PONTO_ALUNO', Integer, ForeignKey(
        'QSE_ALUNO.REFERENCIAL'))
    tipo = Column('TIPO', String(DEFAULT_STRING_LENGTH))
    ref_tipo = Column('REF_TIPO', Integer)
    pontos = Column('PONTOS', Integer)
    valor = Column('VALOR', Integer)


class QseAluno(Base):
    __tablename__ = 'QSE_ALUNO'

    referencial = Column('REFERENCIAL', Integer, primary_key=True)
    ref_aluno = Column('REF_ALUNO', Integer, ForeignKey(
        'ACAD_ALUNOS.A000'))
    ref_tipo = Column('NIVEL', Integer)
    pontos = Column('PONTOS', Integer)
    valor = Column('REF_PERIODO', Integer)
