/* Registro de decisiones del gerente: analizar → decidir → ejecutar → medir.
   Vive en el TPS (dato operativo que escribe la app). Re-ejecutable.
   decisiones          : qué se decidió, quién, hasta cuándo y con qué indicador/meta se mide.
   decision_eventos    : historial inmutable de cambios de estado (auditoría: quién, cuándo, de→a, motivo).
   decision_mediciones : valores observados del indicador con fecha (evidencia del avance). */
USE TPS_Elite_Retail;
GO
IF OBJECT_ID('decisiones') IS NULL
CREATE TABLE decisiones(
    decision_id   INT IDENTITY PRIMARY KEY,
    fecha         DATE NOT NULL DEFAULT CAST(GETDATE() AS DATE),
    alternativa   NVARCHAR(200) NOT NULL,
    estado        NVARCHAR(20) NOT NULL DEFAULT 'Aprobada'
                  CONSTRAINT ck_decision_estado CHECK (estado IN ('Aprobada','En curso','Hecha','Descartada')),
    responsable   NVARCHAR(100) NOT NULL,
    fecha_limite  DATE NULL,
    kpi           NVARCHAR(30) NOT NULL,
    valor_inicial FLOAT NOT NULL,
    meta          FLOAT NOT NULL,
    nota          NVARCHAR(300) NULL,
    decidido_por  NVARCHAR(40) NOT NULL,
    actualizado   DATETIME2 NOT NULL DEFAULT SYSDATETIME()
);
GO
IF NOT EXISTS (SELECT 1 FROM sys.check_constraints WHERE name='ck_decision_kpi')
    ALTER TABLE decisiones ADD CONSTRAINT ck_decision_kpi CHECK (kpi IN ('ventas_mes','margen_pct','ticket','clientes_riesgo'));
IF NOT EXISTS (SELECT 1 FROM sys.check_constraints WHERE name='ck_decision_meta')
    ALTER TABLE decisiones ADD CONSTRAINT ck_decision_meta CHECK (meta <> valor_inicial);
IF NOT EXISTS (SELECT 1 FROM sys.indexes WHERE name='ix_decisiones_estado')
    CREATE INDEX ix_decisiones_estado ON decisiones(estado, fecha_limite);
GO
IF OBJECT_ID('decision_eventos') IS NULL
CREATE TABLE decision_eventos(
    evento_id     INT IDENTITY PRIMARY KEY,
    decision_id   INT NOT NULL REFERENCES decisiones(decision_id),
    fecha         DATETIME2 NOT NULL DEFAULT SYSDATETIME(),
    estado_antes  NVARCHAR(20) NULL,
    estado_nuevo  NVARCHAR(20) NOT NULL,
    comentario    NVARCHAR(300) NULL,
    usuario       NVARCHAR(40) NOT NULL
);
IF OBJECT_ID('decision_mediciones') IS NULL
CREATE TABLE decision_mediciones(
    medicion_id   INT IDENTITY PRIMARY KEY,
    decision_id   INT NOT NULL REFERENCES decisiones(decision_id),
    fecha         DATETIME2 NOT NULL DEFAULT SYSDATETIME(),
    valor         FLOAT NOT NULL,
    origen        NVARCHAR(20) NOT NULL CONSTRAINT ck_medicion_origen CHECK (origen IN ('automatica','manual')),
    nota          NVARCHAR(300) NULL,
    usuario       NVARCHAR(40) NOT NULL
);
GO
-- La app solo agrega filas y cambia el estado; nunca borra ni reescribe el historial.
GRANT SELECT, INSERT ON dbo.decisiones TO app_elite;
GRANT UPDATE (estado, actualizado) ON dbo.decisiones TO app_elite;
GRANT SELECT, INSERT ON dbo.decision_eventos TO app_elite;
GRANT SELECT, INSERT ON dbo.decision_mediciones TO app_elite;
GO
