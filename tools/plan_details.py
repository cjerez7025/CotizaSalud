"""Datos detallados de cada plan, tomados de las fichas comerciales de Bupa Seguros
y del Portal de Venta Asistida de Bupa (productos.bupa.cl, revisado el 2026-11-26).

Si Bupa cambia una ficha, se edita aqui y se vuelve a correr build_pages.py.
"""

# Planes que no estaban en el sitio original. Se agregan a index_13.html (fichas)
# y tienen su propia pagina. Los datos de plan salen de aqui.
NEW_PLANS = {
    'proteccion-70-25': dict(
        name='+ Protección 70/25', tag='Exclusivo Fonasa',
        feats=['70% hospitalario y 25% ambulatorio sobre el copago',
               'Extensión catastrófica hasta UF 9.500',
               'Incluye seguro de vida por muerte accidental (UF 500)'],
        price_label='Tope anual', price='UF 500 /año',
        img='images/plans/proteccion-70-70.jpg', eyebrow='Exclusivo Fonasa',
        blurb='70% de cobertura hospitalaria y 25% ambulatoria en Clínica Bupa Santiago, Clínica Bupa Reñaca y toda la red IntegraMédica, con extensión catastrófica hasta UF 9.500 y seguro de vida incluido.'),
    'multisalud-pro': dict(
        name='MultiSalud PRO', tag='Exclusivo Fonasa · Tramos B, C o D',
        feats=['Hasta 90% hospitalario y 90% ambulatorio en la red preferente',
               '3 redes de prestadores a elección',
               'Extensión catastrófica hasta UF 7.500 adicionales'],
        price_label='Tope anual', price='UF 1.500 /año',
        img='images/plans/multisalud.jpg', eyebrow='Exclusivo Fonasa',
        blurb='La versión con más cobertura ambulatoria de MultiSalud: hasta 90% en hospitalización y también en atención ambulatoria en la red preferente, con extensión catastrófica hasta UF 7.500 adicionales.'),
    'cuidado-total-80': dict(
        name='Cuidado Total 80', tag='Libre elección · Isapre o Fonasa',
        feats=['80% de bonificación en clínicas de libre elección',
               'Consultas y videoconsultas ilimitadas',
               'Incluye maternidad, salud mental y urgencias'],
        price_label='Tope anual', price='UF 600 /año',
        img='images/plans/cuidado-total-70.jpg', eyebrow='Mayor cobertura',
        blurb='80% de bonificación en clínicas de libre elección, consultas ilimitadas y cobertura hasta UF 600 al año.'),
    'bupa-60-mas': dict(
        name='Bupa 60+ Protección', tag='Desde los 60 años · Isapre o Fonasa',
        feats=['50% o 70% de cobertura en consultas, exámenes, urgencias y kinesiología',
               'Sin declaración de salud, sin deducible y sin bonificación mínima',
               'Exámenes preventivos a costo $0 y orientación médica telefónica 24/7'],
        price_label='Desde', price='UF 0,88 /mes',
        img='images/plans/adulto-mayor.jpg', eyebrow='Desde los 60 años',
        blurb='Seguro para mayores de 60 años con 50% o 70% de cobertura en Clínica Bupa Santiago, Clínica Bupa Reñaca y la red IntegraMédica, sin declaración de salud ni deducible y con tope anual de UF 200.'),
    'mi-dental-integramedica': dict(
        name='Mi Dental IntegraMédica 65%', tag='Plan dental · Sin sistema previsional',
        feats=['1 limpieza dental anual con costo $0',
               '65% de descuento en todos los tratamientos IntegraMédica',
               'Sin declaración de salud ni deducible; cubre preexistencias'],
        price_label='Descuento', price='65% dcto.',
        img='images/plans/integramedica-100.jpg', eyebrow='Plan dental',
        blurb='Limpieza dental anual a costo $0 y 65% de descuento en todos los tratamientos de la red dental IntegraMédica.'),
}

SALCOBRAND_CT = ('Descuentos en medicamentos ambulatorios en Salcobrand: con receta, 50% en genéricos y 30% en marca; '
                 'sin receta, 15% en genéricos y 10% en marca. Tope mensual de $25.000 por asegurado.')
DENTAL_RED = ('Beneficio dental en IntegraMédica: control preventivo, consulta de diagnóstico e interconsultas y 1 limpieza bucal al año sin costo; '
              '65% de descuento en acciones de prevención (sellantes, fluoración) y radiografías de diagnóstico, y 60% en otros tratamientos dentales, '
              'sobre el arancel IntegraMédica.')
VIDEO_CT = '4 videoconsultas de medicina general al año por asegurado con 100% de cobertura en IntegraMédica y Clínicas Bupa.'
def salcobrand_15(codigo):
    return ('Descuentos en farmacias Salcobrand (indica el código %s): con receta, 50%% en genéricos y 20%% en marca; '
            'sin receta, 15%% en genéricos y 10%% en marca. Tope mensual de $15.000 por asegurado en cada caso.' % codigo)


def _ct(pct, tope, consulta, kine, kine_yr, dia_cama, uti, mental, mental_yr, consulta_sin_bonif):
    sin_bonif = ('Hasta UF 2 al año (si eres de Isapre, presenta la boleta con timbre de no bonificable)'
                 if consulta_sin_bonif else 'Sin cobertura')
    return dict(
        pol='POL320250008',
        rows=[
            ('Consultas y videoconsultas de medicina general y especialidad (incluye urgencia)', '%s%% · hasta UF %s por consulta' % (pct, consulta)),
            ('Nutricionista', '%s%% · hasta UF %s por consulta' % (pct, consulta)),
            ('Exámenes de laboratorio e imagenología, procedimientos diagnósticos y terapéuticos, exámenes preventivos (mamografía, antígeno prostático, PAP) y cirugía ambulatoria', '%s%% · sin tope' % pct),
            ('Kinesiología y fonoaudiología', '%s%% · hasta UF %s por sesión, máximo UF %s al año' % (pct, kine, kine_yr)),
            ('Consultas médicas sin bonificación de Isapre o Fonasa', sin_bonif),
            ('Hospitalización y cirugías', '%s%% · día cama hasta UF %s diarios y UTI, UCI o incubadora hasta UF %s diarios; honorarios, pabellón, insumos, medicamentos y exámenes sin tope' % (pct, dia_cama, uti)),
            ('Maternidad', '%s%% · parto normal hasta UF 20, cesárea UF 30, aborto no voluntario UF 10 y complicaciones del embarazo UF 20, por evento' % pct),
            ('Salud mental ambulatoria (psicología, psiquiatría y psicopedagogía)', '%s%% · hasta UF %s por prestación, máximo UF %s al año' % (pct, mental, mental_yr)),
            ('Prótesis y órtesis (no dentales)', 'Hasta UF 20 al año (auditivas hasta UF 10, dentro del mismo tope); prótesis cardíacas de alta complejidad hasta UF 40'),
            ('Otras coberturas anuales', 'Óptica UF 3 · cirugía ocular láser UF 10 · cirugía bariátrica UF 10 · disforia de género UF 15 · injertos hematopoyéticos UF 20 · vendas y yesos UF 5 · trasplante: donante vivo UF 30 y donante post mortem UF 20'),
            ('Ambulancia terrestre y cobertura internacional por accidente', 'Sin tope'),
            ('Cobertura GES / CAEC', '100%'),
            ('Tope anual por beneficiario', 'UF %s' % tope),
        ],
        requisitos=[
            'Estar afiliado a Isapre o a Fonasa (tramos B, C o D).',
            'Completar la solicitud de incorporación con declaración de salud de todo el grupo familiar.',
            'Titular: desde los 18 años y hasta 75 años y 364 días al ingresar; sin límite de edad de permanencia.',
            'Dependientes (cónyuge o conviviente civil, hijos, padres, hermanos, abuelos, nietos, tíos, sobrinos, suegros y amigos): '
            'desde los 14 días de vida hasta 75 años y 364 días.',
        ],
        condiciones=[
            'Deducible de UF 1 al año por beneficiario, con un máximo de UF 3 por grupo familiar. Es $0 si te atiendes en la red de prestadores preferentes de Bupa Seguros.',
            'Bonificación mínima (BMI): 50% para Isapre y 25% para Fonasa. Si tu sistema previsional aporta menos que eso, el seguro calcula sobre el costo directo descontando ese porcentaje.',
            ('El seguro opera en exceso de tu Isapre o Fonasa: los gastos que tu sistema previsional no bonifica no tienen cobertura, salvo las consultas médicas, que se cubren hasta UF 2 al año.'
             if consulta_sin_bonif else
             'El seguro opera en exceso de tu Isapre o Fonasa: los gastos que tu sistema previsional no bonifica no tienen cobertura.'),
            'Las coberturas ambulatorias se bonifican en línea a través de I-Med.',
            'En la red Bupa la cobertura aumenta: +12% en laboratorio e imagenología de IntegraMédica y +10% en laboratorio, imagenología, día cama, pabellón y servicios hospitalarios en Clínica Bupa Santiago, Reñaca y Antofagasta.',
            'Cobertura en el extranjero solo por accidente, con una permanencia de hasta 30 días.',
            'Cirugía bariátrica (con IMC de 40 o más), maxilofacial no accidental, septoplastía funcional, disforia de género y reducción mamaria tienen cobertura desde el primer año de vigencia.',
            'Pago mensual con cargo automático a tarjeta de crédito. Si contratas entre el 1 y el 30 del mes, la vigencia comienza el primer día hábil del mes siguiente.',
        ],
        adicionales=[VIDEO_CT, SALCOBRAND_CT, DENTAL_RED],
        exclusiones=[
            'Medicamentos e insumos en la atención de urgencia.',
            'Psicología y psiquiatría en las consultas ilimitadas (la salud mental tiene su propia cobertura).',
            ('Gastos que tu Isapre o Fonasa no bonifica (salvo consultas médicas, hasta UF 2 al año).'
             if consulta_sin_bonif else 'Gastos que tu Isapre o Fonasa no bonifica.'),
            'Otras exclusiones según las condiciones generales de la póliza (POL320250008).',
        ],
        ded='UF 1 al año por beneficiario (máx. UF 3 por grupo familiar); $0 en la red de prestadores preferentes Bupa',
        edades='Titular de 18 a 75 años y 364 días; sin límite de permanencia',
    )


DETAIL = {}
# Topes por plan segun el Portal de Venta Asistida (POL320250008). En Cuidado Total 70 el portal
# indica "sin cobertura" para consultas medicas no bonificadas por el sistema previsional.
DETAIL['cuidado-total-70'] = _ct(70, '400', '1', '0,5', '7', '4', '6', '0,8', '6', False)
DETAIL['cuidado-total-60'] = _ct(60, '250', '0,6', '0,3', '5', '4', '6', '0,6', '5', True)
DETAIL['cuidado-total-80'] = _ct(80, '600', '1,3', '0,7', '10', '5', '7', '0,8', '6', True)
DETAIL['cuidado-total-60']['ejemplo'] = dict(
    title='Ejemplo de copago',
    head=('Concepto', 'Caso A: tu Isapre aporta 30%', 'Caso B: tu Isapre aporta 60%'),
    rows=[('Costo de la consulta', '$50.000', '$50.000'),
          ('Aporte de la Isapre', '$15.000 (30%)', '$30.000 (60%)'),
          ('Tu copago antes del seguro', '$35.000', '$20.000'),
          ('Base del seguro para el reembolso', '$25.000', '$20.000'),
          ('Reembolso del seguro (60%)', '$15.000', '$12.000'),
          ('Copago final', '$20.000', '$8.000')],
    note='Ejemplo de la ficha comercial, con una bonificación mínima de Isapre de 50%. Si el aporte de tu Isapre es menor al 50%, el seguro calcula sobre el costo de la prestación descontando ese porcentaje.',
)

DETAIL['seguro-catastrofico'] = dict(
    pol='POL320260105',
    rows=[
        ('Cobertura', '100% para afiliados a Isapre y 50% para afiliados a Fonasa, sobre las prestaciones que cubre tu sistema de salud'),
        ('Prestaciones sin cobertura previsional', '50% para afiliados a Isapre y 25% para afiliados a Fonasa'),
        ('Hospitalización y atención ambulatoria', 'Día cama, servicios hospitalarios, honorarios médico quirúrgicos, cirugía dental por accidente, cirugía ambulatoria, consultas, exámenes, imagenología y procedimientos: sin tope por evento'),
        ('Ampliación de beneficios', 'Quimioterapia, radioterapia, medicamentos antineoplásicos, kinesiología y rehabilitación sin tope por evento · ambulancia terrestre UF 20 y aérea UF 20 · prótesis y órtesis UF 100, por evento'),
        ('Medicamentos ambulatorios con receta', '50% (genéricos, de marca y originales), una vez cubierto el deducible'),
        ('Tope por evento', 'UF 30.000 hasta los 69 años · UF 5.000 desde los 70 años'),
        ('Duración del evento', '3 años'),
        ('Deducible por evento', 'UF 100 hasta los 65 años · UF 200 desde los 66 años'),
        ('Deducible $0', 'Cáncer primario, infarto al miocardio, trasplante de órganos mayores, accidente vascular encefálico y apendicitis'),
        ('Carencia', 'Sin carencia en prestadores Bupa · 60 días desde el inicio de la vigencia en otros prestadores'),
        ('Dónde atenderte', 'Libre elección: tú eliges el centro médico o la clínica'),
    ],
    tarifas=dict(
        title='Tarifa mensual por edad',
        head=('Edad', 'Tarifa mensual'),
        rows=[('0 a 17 años', 'UF 0,25'), ('18 a 25 años', 'UF 0,39'), ('26 a 35 años', 'UF 0,49'),
              ('36 a 45 años', 'UF 0,64'), ('46 a 55 años', 'UF 0,91'), ('56 a 59 años', 'UF 1,26'),
              ('60 a 64 años', 'UF 1,81'), ('65 a 70 años', 'UF 1,95'), ('71 a 75 años', 'UF 3,21'),
              ('76 a 80 años', 'UF 4,89'), ('81 a 90 años', 'UF 6,10'), ('91 años en adelante', 'UF 6,79')],
        note='Tarifas brutas mensuales en UF, con recaudación anticipada de prima. La edad se calcula al inicio de la vigencia y, en cada renovación, la tarifa se ajusta al tramo de edad de cada asegurado (desde los 76 años aplica solo a renovaciones, porque el ingreso es hasta los 75 años y 364 días).',
    ),
    requisitos=[
        'Estar afiliado a Isapre o a Fonasa (tramos B, C o D).',
        'Declaración personal de salud (DPS) aprobada.',
        'Titular: desde los 18 años y hasta 75 años y 364 días al ingresar; sin límite de edad de permanencia.',
        'Dependientes (cónyuge o conviviente civil, hijos, padre y madre): desde los 14 días de vida hasta 75 años y 364 días.',
    ],
    condiciones=[
        'Es un seguro de libre elección: cubre prestaciones no cubiertas por tu Isapre o Fonasa y se activa ante enfermedades, accidentes y tratamientos oncológicos de alto costo.',
        'Cubre hospitalización (día cama, servicios hospitalarios, honorarios), cirugía ambulatoria, consultas, exámenes, imagenología, quimioterapia, radioterapia, kinesiología y rehabilitación, traslado en ambulancia y prótesis y órtesis.',
        'La cobertura de medicamentos ambulatorios con receta (50%) se activa una vez cubierto el deducible.',
    ],
    adicionales=[
        'Telemedicina Bupa para videoconsultas generales y de especialidad en IntegraMédica, desde la Sucursal virtual de bupaseguros.cl.',
        'Servicios digitales de bienestar: rutinas de ejercicio, guías nutricionales, meditación y orientación de síntomas.',
    ],
    exclusiones=[
        'Preexistencias no declaradas, o declaradas y excluidas expresamente en la póliza.',
        'Parto normal y cesárea; aborto involuntario y complicaciones del embarazo o del parto cuando el embarazo comenzó antes de la vigencia.',
        'Hospitalización por causas psiquiátricas y enfermedades psicológicas y psiquiátricas.',
        'Tratamientos de fertilidad, infertilidad y esterilidad.',
        'Cirugías o tratamientos con fines estéticos, salvo que se deban a una lesión accidental; cirugía bariátrica con IMC menor a 40; reducción o aumento mamario y rinoplastía.',
        'Estudios y tratamientos por talla baja, gigantismo y hormonas del crecimiento.',
        'SIDA o cualquier cuadro causado o favorecido por el virus VIH, sus consecuencias y complicaciones.',
        'Otras exclusiones según las condiciones generales de la póliza (POL320260105).',
    ],
    ded='UF 100 por evento (UF 200 desde los 66 años); $0 en 5 patologías graves',
    edades='Titular de 18 a 75 años y 364 días; sin límite de permanencia',
)

_PROT_ADIC = [salcobrand_15('"Bupa Más Protección"'),
              'Seguro de vida por muerte accidental: indemnización de UF 500 a los beneficiarios designados en la solicitud.']
_PROT_REQ = [
    'Estar afiliado a Fonasa (tramos B, C o D).',
    'Completar la solicitud de incorporación con declaración de salud de todo el grupo familiar.',
    'Titular: desde los 18 años y hasta 75 años y 364 días al ingresar; sin límite de edad de permanencia.',
    'Dependientes (cónyuge o conviviente civil, hijos, padres, hermanos, abuelos, nietos, tíos, sobrinos, suegros y amigos): '
    'desde los 14 días de vida hasta 75 años y 364 días.',
]


def _prot(hosp, amb):
    return dict(
        pol='POL320220199',
        rows=[
            ('Seguro Base de Salud', 'Tope anual por beneficiario de UF 500'),
            ('Hospitalización y cirugías (día cama, UTI, honorarios del staff Bupa, pabellón, insumos, medicamentos, exámenes, cirugía ambulatoria, PAD y PAE)', '%s%% sobre el copago · sin tope por evento ni anual' % hosp),
            ('Atención ambulatoria (consultas, exámenes, imagenología, procedimientos y exámenes preventivos)', '%s%% sobre el copago · sin tope por evento ni anual' % amb),
            ('Consultas', 'Medicina general y especialidad presenciales ilimitadas, y videoconsultas ilimitadas (no cubre psicología ni psiquiatría); nutricionista 3 al año'),
            ('Consultas de urgencia', 'Incluidas, solo en Clínica Bupa Santiago o Clínica Bupa Reñaca (sin insumos ni medicamentos)'),
            ('Maternidad', 'Parto normal hasta UF 20, cesárea UF 30, aborto no voluntario UF 10 y complicaciones del embarazo UF 20, por evento'),
            ('Oncología', 'Quimioterapia, radioterapia, drogas antineoplásicas, implante mamario post mastectomía y trasplante de médula ósea sin tope; PET-CT 1 al año'),
            ('Otras coberturas anuales', 'Prótesis y órtesis UF 20 (auditivas UF 10) · prótesis cardíacas UF 40 · injertos hematopoyéticos UF 20 · cirugía ocular láser, bariátrica y rinolaringológica UF 10 cada una · ambulancia terrestre (hasta 50 km) UF 10'),
            ('Extensión catastrófica', '100% sobre el copago hasta UF 9.500 al año, una vez consumido el tope base'),
            ('Muerte accidental', 'Indemnización de UF 500'),
            ('Dónde se usa', 'Clínica Bupa Santiago, Clínica Bupa Reñaca y toda la red IntegraMédica'),
        ],
        requisitos=_PROT_REQ,
        condiciones=[
            'Deducible: UF 0,5 al año por beneficiario en cobertura ambulatoria y UF 5 al año en cobertura hospitalaria y cirugías.',
            'En prestaciones convenidas entre los prestadores del plan y Fonasa, el seguro bonifica como complemento a la cobertura de Fonasa; en las no convenidas, actúa sobre el valor acordado entre Bupa Seguros y el prestador.',
            'El seguro opera en exceso del sistema previsional, de Bienestar u otro seguro adicional.',
            'Para prestaciones convenidas con Fonasa, la atención se hace con Bono PAD y después se pide el reembolso del copago a la compañía; las urgencias vitales en Clínica Bupa Santiago se reembolsan con PAE.',
            'Pago mensual con cargo automático a tarjeta de crédito.',
        ],
        adicionales=_PROT_ADIC,
        exclusiones=['Exclusiones y demás condiciones según la póliza POL320220199.'],
        ded='UF 0,5 al año ambulatorio y UF 5 al año hospitalario, por beneficiario',
        edades='Titular de 18 a 75 años y 364 días; sin límite de permanencia',
    )


# El portal de Bupa ya no muestra la promocion "sin deducible": rige el deducible de la poliza.
DETAIL['proteccion-80-70'] = _prot(80, 70)
DETAIL['proteccion-70-25'] = _prot(70, 25)
DETAIL['proteccion-70-70'] = _prot(70, 70)

DETAIL['proteccion-ambulatorio-70'] = dict(
    pol='POL320240029',
    rows=[
        ('Cobertura', '70% sobre el copago en atención ambulatoria'),
        ('Consultas de medicina general', 'Presenciales y videoconsultas ilimitadas'),
        ('Consultas médicas de especialidad', 'Presenciales y videoconsultas ilimitadas (no cubre psicología ni psiquiatría)'),
        ('Nutricionista', '3 consultas al año'),
        ('Exámenes', 'Laboratorio e imagenología simples y complejos; exámenes preventivos (mamografía, antígeno prostático, PAP, endoscopía y colonoscopía)'),
        ('Procedimientos', 'Diagnósticos y terapéuticos simples y complejos'),
        ('Urgencia ambulatoria', 'Incluida, solo en la red de prestadores; si la atención deriva en una hospitalización, ninguna prestación de ese evento queda cubierta'),
        ('Tope anual por beneficiario', 'UF 250'),
        ('Dónde se usa', 'Clínica Bupa Santiago, Clínica Bupa Reñaca y toda la red IntegraMédica, con médicos del staff del prestador'),
    ],
    requisitos=[
        'Estar afiliado a Fonasa (tramos B, C o D).',
        'Completar la solicitud de incorporación con declaración de salud de todo el grupo familiar.',
        'Titular: desde los 18 años y hasta 75 años y 364 días al ingresar; sin límite de edad de permanencia.',
        'Dependientes (cónyuge o conviviente civil, hijos, padres, hermanos, abuelos, nietos, tíos, sobrinos, suegros y amigos): desde los 14 días de vida hasta 75 años y 364 días.',
    ],
    condiciones=[
        'Deducible de UF 0,5 al año por beneficiario en cobertura ambulatoria.',
        'En prestaciones convenidas entre los prestadores del plan y Fonasa, el seguro bonifica como complemento a la cobertura de Fonasa; en las no convenidas, actúa sobre el valor acordado entre Bupa Seguros y el prestador.',
        'No incluye insumos ni medicamentos.',
        'El seguro opera en exceso del sistema previsional, de Bienestar u otro seguro adicional.',
    ],
    adicionales=[],
    exclusiones=[
        'Hospitalización y cirugías: este plan no tiene cobertura hospitalaria.',
        'Psicología y psiquiatría.',
        'Insumos y medicamentos.',
        'Otras exclusiones según las condiciones generales de la póliza (POL320240029).',
    ],
    ded='UF 0,5 al año por beneficiario',
    edades='Titular de 18 a 75 años y 364 días; sin límite de permanencia',
)

_MS_REDES = ('Red preferente: Clínica Bupa Santiago, Clínica Bupa Reñaca e IntegraMédica · '
             'Red 1: Clínica Dávila (no incluye Dávila Vespucio) e Interclínica · '
             'Red 2: Clínica Santa María, Clínica Bupa Antofagasta y Andes Salud')


def _ms(pref, red1, red2, ext_row):
    rows = [
        ('Seguro Base de Salud', 'Tope anual por beneficiario de UF 1.500'),
        ('Red preferente', '%s hospitalario y cirugías · %s ambulatorio' % pref),
        ('Red 1', '%s hospitalario y cirugías · %s ambulatorio' % red1),
        ('Red 2', '%s hospitalario y cirugías · %s ambulatorio' % red2),
        ('Prestadores de cada red', _MS_REDES),
        ('Consultas', 'Medicina general y especialidad, presenciales y videoconsultas ilimitadas (no incluye psicología ni psiquiatría)'),
        ('Salud mental ambulatoria (psicología y psiquiatría)', 'Hasta UF 0,5 por prestación y UF 5 al año'),
        ('Hospitalización', 'Incluye medicamentos e insumos hospitalarios, oncología, maternidad, prótesis y órtesis y ambulancia terrestre (hasta 50 km)'),
        ('Extensión catastrófica', 'En 2 capas, hasta UF 7.500 al año: capa 1 hasta UF 2.500 y capa 2 hasta UF 5.000 adicionales'),
    ]
    if ext_row:
        rows.append(('Cobertura de la extensión catastrófica', ext_row))
    return dict(
        pol='POL320230458',
        rows=rows,
        requisitos=[
            'Estar afiliado a Fonasa (tramos B, C o D).',
            'Completar la solicitud de incorporación con declaración de salud de todo el grupo familiar.',
            'Titular: desde los 18 años y hasta 75 años y 364 días al ingresar; sin límite de edad de permanencia.',
            'Dependientes (cónyuge o conviviente civil, hijos, padres, hermanos, abuelos, nietos, tíos, sobrinos, suegros y amigos): desde los 14 días de vida hasta 75 años y 364 días.',
        ],
        condiciones=[
            'Opera con 3 redes de prestadores privados en la Región Metropolitana y en las principales regiones. La cobertura cambia según la red, y la compañía puede modificar los prestadores de cada una.',
            'Deducible: UF 1 al año por beneficiario en cobertura ambulatoria, salud mental y órtesis, y UF 5 al año en cobertura hospitalaria y cirugías, maternidad, oncología, prótesis, injertos hematopoyéticos y traslado en ambulancia.',
            'En prestaciones convenidas entre los prestadores y Fonasa, el seguro bonifica como complemento a la cobertura de Fonasa; en las no convenidas, actúa sobre el valor acordado entre Bupa Seguros y el prestador.',
            'El seguro opera en exceso del sistema previsional, de Bienestar u otro seguro adicional.',
            'Cirugía bariátrica (con IMC de 40 o más), rinolaringológica, reducción mamaria, láser ocular y reasignación de sexo tienen cobertura desde el primer año de vigencia.',
        ],
        adicionales=[salcobrand_15('"Bupa MultiSalud"')],
        exclusiones=[
            'Atenciones fuera de la red de prestadores del plan.',
            'Psicología y psiquiatría dentro de las consultas ilimitadas (la salud mental tiene su propia cobertura).',
            'Otras exclusiones según las condiciones generales de la póliza (POL320230458).',
        ],
        ded='UF 1 ambulatorio y UF 5 hospitalario al año, por beneficiario',
        edades='Titular de 18 a 75 años y 364 días; sin límite de permanencia',
    )


DETAIL['multisalud'] = _ms(('90%', '70%'), ('80%', '60%'), ('50%', '50%'),
                           '100% en red preferente · 90% en Red 1 · no aplica en Red 2')
# MultiSalud PRO: misma poliza, topes y deducibles; mas cobertura por red (portal de Bupa, 2026-11).
# El portal no detalla los porcentajes de la extension catastrofica por red, asi que no se publican.
DETAIL['multisalud-pro'] = _ms(('90%', '90%'), ('80%', '70%'), ('70%', '60%'), None)

DETAIL['complementa'] = dict(
    pol='POL320260033',
    rows=[
        ('Cómo funciona', 'Cubre el copago en la misma proporción que tu plan de Isapre (si tu plan cubre 80%, Complementa cubre 80% de tu copago)'),
        ('Hospitalización y cirugías', 'Libre elección, excepto Clínica Universidad de los Andes, Clínica Las Condes y Clínica Alemana · día cama, UTI, honorarios, pabellón, insumos, medicamentos, exámenes y procedimientos sin tope por evento ni anual'),
        ('Oncología', 'Quimioterapia, radioterapia, drogas antineoplásicas y biológicas, trasplante de médula ósea e implante mamario post mastectomía: sin tope'),
        ('Maternidad', 'Parto normal, cesárea, aborto no voluntario y complicaciones del embarazo: hasta UF 8 al año cada uno'),
        ('Atención ambulatoria', 'Consultas y videoconsultas, nutricionista, exámenes, imagenología, procedimientos y cirugía ambulatoria sin tope; exclusiva en Clínica Bupa Santiago, Clínica Bupa Reñaca e IntegraMédica'),
        ('Kinesiología, fonoaudiología, terapia ocupacional y ambulancia terrestre', 'Hasta UF 8 al año cada una'),
        ('Psicología y psiquiatría ambulatoria', 'Hasta UF 8 al año'),
        ('Cirugías rinolaringológica, maxilofacial no accidental, reducción mamaria, bariátrica, reasignación de sexo, ocular láser y vasectomía', 'Hasta UF 8 al año cada una'),
        ('Prótesis, órtesis, injertos y trasplantes', 'Sin tope por evento ni anual'),
        ('Deducible GES / CAEC', 'Hasta UF 126 por evento'),
        ('Deducible y bonificación mínima', 'Sin deducible y sin BMI'),
        ('Tope anual por beneficiario', 'UF 500'),
    ],
    requisitos=[
        'Estar y permanecer afiliado a Isapre durante toda la vigencia del seguro. No cubre a afiliados a Fonasa.',
        'Completar la solicitud de incorporación con declaración de salud de todo el grupo familiar.',
        'Titular: desde los 18 años y hasta 70 años y 364 días al ingresar; sin límite de edad de permanencia.',
        'Dependientes (cónyuge o conviviente civil, hijos, padres, hermanos, abuelos, nietos, tíos, primos, sobrinos, suegros y amigos): desde los 14 días de vida hasta 70 años y 364 días.',
    ],
    condiciones=[
        'Si tu Isapre no bonifica una prestación, el seguro tampoco la cubre.',
        'La cobertura ambulatoria es exclusiva en Clínica Bupa Santiago, Clínica Bupa Reñaca y los centros médicos IntegraMédica, con bonificación en línea a través de I-Med.',
        'El seguro opera en exceso de tu Isapre, de Bienestar u otro seguro adicional.',
        'Cirugía bariátrica (con IMC de 40 o más), maxilofacial no accidental, rinolaringológica, reasignación de sexo, vasectomía y reducción mamaria tienen cobertura desde el primer año de vigencia.',
        'Cirugía láser ocular para miopía, hipermetropía y astigmatismo con más de 5 dioptrías en cada ojo.',
    ],
    adicionales=[],
    exclusiones=[
        'Afiliados a Fonasa u otros sistemas previsionales distintos de Isapre.',
        'Hospitalizaciones en Clínica Universidad de los Andes, Clínica Las Condes y Clínica Alemana.',
        'Otras exclusiones según las condiciones generales de la póliza (POL320260033).',
    ],
    ded='Sin deducible y sin bonificación mínima (BMI)',
    edades='Titular de 18 a 70 años y 364 días; sin límite de permanencia',
)

DETAIL['integramedica-100'] = dict(
    pol=None,
    rows=[
        ('Cobertura', '100% sobre el copago, después de aplicar tu Isapre o Fonasa y cualquier otro seguro vigente'),
        ('Consultas médicas', 'Medicina general y de especialidad (no incluye psiquiatría ni psicología) y nutricionista con prescripción médica'),
        ('Exámenes', 'Laboratorio y anatomía patológica; radiografías, ecografías y ecotomografías'),
        ('Con carencia de 4 meses', 'Scanner (TAC), resonancia magnética, procedimientos diagnósticos y terapéuticos y kinesiología'),
        ('Kinesiología', 'Hasta 12 sesiones al año (incluye sesión de evaluación)'),
        ('Tope anual por beneficiario', 'UF 60'),
        ('Dónde se usa', 'Centros médicos IntegraMédica del país; la bonificación es en línea mediante el sistema I-Med'),
    ],
    requisitos=[
        'Estar afiliado a Isapre o a Fonasa (grupos B, C y D).',
        'No requiere declaración de salud y cubre preexistencias.',
        'Contratante: desde los 18 años y hasta 64 años y 364 días al ingresar; permanencia hasta 74 años y 364 días.',
        'Beneficiarios dependientes: desde el nacimiento hasta 64 años y 364 días; no necesitan tener un vínculo familiar con el contratante.',
    ],
    condiciones=[
        'Sin deducible.',
        'Las prestaciones cubiertas por el plan que no tengan cobertura de tu sistema previsional se bonifican al 50%.',
        'La cobertura se basa en la oferta de servicios médicos disponibles en los centros IntegraMédica del país.',
        'El plan opera presentando la cédula de identidad en el centro médico. Los menores de 18 años deben ir acompañados por un adulto.',
        'Si contratas entre el 1 y el 30 del mes, la vigencia comienza el primer día hábil del mes siguiente.',
    ],
    adicionales=[
        'Descuentos en medicamentos en compras presenciales en Salcobrand: con receta, 50% en genéricos y 20% en marca; sin receta, 15% en genéricos y 10% en marca. Tope mensual de $15.000 por beneficiario.',
    ],
    exclusiones=[
        'Prestaciones de salud mental.',
        'Cirugía oftalmológica.',
        'Fonoaudiología, terapia ocupacional y psicopedagogía.',
        'Dermoestética.',
        'Insumos, medicamentos y ortopedia.',
        'Cualquier prestación que no forme parte de la oferta de IntegraMédica.',
    ],
    ded='Sin deducible',
    edades='Contratante de 18 a 64 años y 364 días; permanencia hasta 74 años y 364 días',
)

DETAIL['adulto-mayor-integramedica-70'] = dict(
    pol=None,
    rows=[
        ('Cobertura', '70% sobre el copago en atenciones médicas dentro de la red de centros médicos IntegraMédica'),
        ('Consultas', 'Medicina general y especialidad, presenciales y por videoconsulta (no incluye psicología ni psiquiatría)'),
        ('Exámenes y procedimientos', 'Laboratorio, imagenología, procedimientos diagnósticos, PCR Covid-19 y papanicolaou (PAP); no incluye exámenes radiológicos complejos'),
        ('Tope por beneficiario', 'UF 25'),
        ('Rescate de riesgo vital', 'Unidad Coronaria Móvil, 24/7 en todo el país: activaciones ilimitadas en emergencias con riesgo vital inminente (ESI 1) y 2 al año en emergencias muy urgentes (ESI 2)'),
        ('Dónde se usa', 'Centros médicos IntegraMédica de Santiago, Copiapó, La Serena, Viña del Mar, Rancagua, Talca y Concepción'),
    ],
    requisitos=[
        'Estar afiliado a Isapre o a Fonasa (tramos B, C o D).',
        'Cubre enfermedades preexistentes (sin preexistencias).',
        'Ingreso desde los 60 años y hasta 84 años y 364 días; permanencia hasta 99 años y 364 días.',
        'Puedes contratarlo para ti, tu cónyuge, pareja, hijos, padres, abuelos, familiares e incluso amigos mayores de 60 años, sin necesidad de vínculo familiar. Quien paga el plan debe ser mayor de 18 años.',
    ],
    condiciones=[
        'Las coberturas se aplican en línea mediante el sistema de huella I-Med, presentando la cédula de identidad en el centro médico.',
        'La cobertura aplica en la red de centros médicos IntegraMédica.',
        'Pago mensual con cargo automático a tarjeta de crédito o débito. Si contratas entre el 1 y el 30 del mes, la vigencia comienza el primer día hábil del mes siguiente.',
        'El plan se renueva automáticamente cada 12 meses.',
    ],
    adicionales=[
        'Descuentos en farmacias Salcobrand (código "Plan Adulto Mayor"): con receta, 60% en genéricos y 40% en marca (tope mensual de $20.000); sin receta, 15% en genéricos y 10% en marca, 15% en vitaminas Vitamin Life, pañales Biocare y accesorios dentales, y 12% en artículos de aseo de marcas propias (tope mensual de $30.000). Solo compras presenciales.',
    ],
    exclusiones=[
        'Consultas, exámenes, tratamientos y rehabilitación de psiquiatría y psicología.',
        'Exámenes radiológicos complejos, ecotomografía ocular y test de reacción cutánea.',
        'Atenciones fuera de la red de centros médicos IntegraMédica.',
    ],
    ded=None,
    edades='Ingreso de 60 a 84 años y 364 días; permanencia hasta 99 años y 364 días',
)

DETAIL['bupa-60-mas'] = dict(
    pol='POL320260183',
    rows=[
        ('Versiones', '60+ Protección 50% y 60+ Protección 70%: mismas prestaciones, red y tope; cambia el porcentaje de cobertura y la tarifa'),
        ('Cobertura', '50% o 70% sobre el copago (según la versión) en atenciones ambulatorias, de urgencia y hospitalizaciones derivadas de urgencia traumatológica'),
        ('Atención ambulatoria', 'Consultas médicas generales y de especialidad (presenciales o por telemedicina Blua; no incluye psicología ni psiquiatría), consulta de urgencia, exámenes de laboratorio e imagenología, procedimientos diagnósticos y kinesiología'),
        ('Kinesiología', 'Hasta 10 sesiones al año'),
        ('Con carencia (se activan desde el 4.º mes)', 'Scanner, resonancia magnética y anatomía patológica; hospitalización derivada de urgencia traumatológica; prótesis y órtesis (hasta UF 50) y ambulancia terrestre (hasta UF 10)'),
        ('Exámenes preventivos', 'Costo $0 en IntegraMédica: hemograma, glicemia, perfil lipídico, función renal, hepática y tiroidea, electrocardiograma y ecografía abdominal; PAP y mamografía para mujeres y antígeno prostático para hombres'),
        ('Tope anual por asegurado', 'UF 200'),
        ('Dónde se usa', 'Clínica Bupa Santiago, Clínica Bupa Reñaca y toda la red nacional de IntegraMédica'),
    ],
    tarifas=dict(
        title='Tarifa mensual por edad',
        head=('Edad', '60+ Protección 50%', '60+ Protección 70%'),
        rows=[('60 a 64 años', 'UF 0,88', 'UF 1,13'), ('65 a 70 años', 'UF 0,99', 'UF 1,28'),
              ('71 a 75 años', 'UF 1,04', 'UF 1,35'), ('76 a 80 años', 'UF 1,17', 'UF 1,52'),
              ('81 años en adelante', 'UF 1,40', 'UF 1,84')],
        note='Tarifas brutas mensuales en UF por asegurado, con recaudación anticipada de prima. La edad se calcula al inicio de la vigencia.',
    ),
    requisitos=[
        'Pertenecer al sistema previsional de Isapre o Fonasa (tramos B, C o D).',
        'Sin declaración de salud.',
        'Titular o dependiente: desde los 60 años y hasta 84 años y 364 días al ingresar; sin límite de edad de permanencia.',
        'Dependientes: cónyuge, conviviente civil, padre, madre y abuelos. Permite contratación para terceros.',
    ],
    condiciones=[
        'Sin bonificación mínima (BMI) y sin deducible.',
        'Cuando la prestación tiene bonificación de Fonasa o de Isapre, el seguro opera como complemento de esa cobertura.',
        'Afiliados a Fonasa: si la prestación no tiene bonificación de Fonasa, el seguro igualmente puede darle cobertura según las condiciones, porcentajes y topes del plan.',
        'Afiliados a Isapre: la prestación debe contar antes con cobertura de la Isapre para que el seguro opere.',
        'La cobertura de prótesis, órtesis y ambulancia solo aplica cuando nace directamente de una urgencia traumatológica cubierta, atendida en la red de prestadores y con derivación hospitalaria del médico tratante.',
        'Pago mensual por mes anticipado, con cargo automático a tarjeta de crédito o débito.',
    ],
    adicionales=[
        'Descuentos en IntegraMédica sobre el copago final: 15% en consultas generales y de especialidad, 20% en exámenes de laboratorio y 25% en imagenología.',
        'Beneficio dental en IntegraMédica: evaluación inicial sin costo, 65% de descuento sobre el arancel y paquete de prótesis a valor preferencial ($490.000, reajustable).',
        'Descuentos en farmacias Salcobrand: con receta, 60% en genéricos y 40% en marca (tope mensual de $20.000); sin receta, 15% en genéricos y 10% en marca, y 15% en vitaminas, pañales de adulto mayor y accesorios dentales (tope mensual de $30.000).',
        'Unidad Coronaria Móvil: orientación médica telefónica 24/7 y rescate ante emergencias con riesgo vital (ilimitado en ESI 1 y 2 activaciones al año en ESI 2).',
        'Bupa Conecta: una ejecutiva guía te acompaña en el uso del seguro, en forma presencial, por WhatsApp o canales digitales.',
        'Beneficios recreativos en línea y presenciales (BondUP) y telemedicina Blua.',
    ],
    exclusiones=[
        'Psicología y psiquiatría.',
        'Hospitalización que no derive de una urgencia traumatológica.',
        'Otras exclusiones según las condiciones generales de la póliza (POL320260183).',
    ],
    ded='Sin deducible y sin bonificación mínima (BMI)',
    edades='Ingreso de 60 a 84 años y 364 días; sin límite de permanencia',
)

DETAIL['mi-dental-integramedica'] = dict(
    pol=None,
    rows=[
        ('Descuento', '65% sobre el arancel IntegraMédica en todos los tratamientos dentales'),
        ('Costo $0', '1 limpieza dental anual (evaluación, destartraje y profilaxis); higiene y profilaxis en niños, 1 al año'),
        ('Radiografías diagnósticas dentales', 'Bitewing bilateral (1 al año) y retroalveolar (4 placas al año)'),
        ('Bonificación', 'En línea mediante I-Med'),
        ('Dónde se usa', 'Centros médicos con clínica dental de la red IntegraMédica'),
    ],
    requisitos=[
        'No requiere pertenecer a ningún sistema previsional.',
        'Sin declaración de salud; cubre preexistencias.',
        'Contratante: desde los 18 años. Ingreso hasta 89 años y 364 días; permanencia hasta 99 años y 364 días.',
        'Beneficiarios: desde el nacimiento hasta 89 años y 364 días, sin necesidad de vínculo familiar con el contratante; al menos uno debe ser mayor de 18 años. Permite contratación para terceros y suscripción digital.',
    ],
    condiciones=[
        'Sin deducible. Plan anualmente renovable.',
        'Cobertura inmediata: el plan rige desde el momento de la contratación.',
        'Se paga un pago inicial al contratar (se cobra al enrolar la tarjeta) y luego un pago mensual, que se carga desde el segundo mes de vigencia.',
        'Se usa presentando la cédula de identidad en cualquier centro dental IntegraMédica del país; agenda y confirma disponibilidad de atención antes de asistir.',
        'Las radiografías diagnósticas que ya hayas pagado no se reembolsan.',
        'La red IntegraMédica está en Santiago, Copiapó, La Serena, Viña del Mar, Rancagua, Talca y Concepción.',
    ],
    adicionales=[
        'Descuentos en farmacias Salcobrand, desde el primer día hábil del mes siguiente a la contratación: con receta, 50% en genéricos y 20% en marca (tope mensual de $20.000); sin receta, 15% en genéricos y 10% en marca (tope mensual de $15.000).',
        '12% de descuento en accesorios dentales (cepillos, enjuagues y pastas dentales).',
    ],
    exclusiones=[
        'Es un plan dental: no cubre atenciones médicas ni hospitalización.',
        'Tratamientos fuera de la red dental IntegraMédica.',
        'Medicamentos recetados en la atención; el descuento no aplica a insumos clínicos ni a servicios de laboratorio.',
    ],
    ded='Sin deducible',
    edades='Contratante desde los 18 años; ingreso hasta 89 años y 364 días',
)

# Pymes: el portal de Bupa (2026-11) ofrece "Pyme Digital" en lugar de Pymes 70 Smart.
# Se mantiene la URL /planes/pymes-70-smart/ para no romper enlaces ni anuncios.
DETAIL['pymes-70-smart'] = dict(
    pol='POL320250069',
    rows=[
        ('Para quién', 'Pymes con entre 5 y 350 colaboradores, afiliados a Isapre o Fonasa'),
        ('Dónde atenderse', 'Libre elección: cada colaborador elige dónde atenderse y sus médicos, con coberturas mejoradas en la red preferente Bupa'),
        ('Coberturas de salud', 'Consultas de medicina general y especialidad (presenciales y por videoconsulta), exámenes simples y de alta complejidad, hospitalización y cirugías, y atención de urgencia'),
        ('Beneficios One Bupa', '+30% de cobertura en laboratorio, ecografía e imagenología de IntegraMédica; +20% en día cama, pabellón y servicios hospitalarios de Clínica Bupa Santiago, Reñaca y Antofagasta'),
        ('Maternidad', 'Gastos ambulatorios y hospitalarios del parto, para titulares y cónyuges (proporcional al tiempo en la póliza)'),
        ('Medicamentos', 'Bonificación en línea en farmacias Salcobrand (franquicia de $2.000)'),
        ('Preexistencias', 'Cubiertas con exclusión de patologías, en empresas sin seguro previo; no pide declaración personal de salud'),
        ('Coberturas opcionales', 'Catastrófica hasta UF 1.000 al año por beneficiario · dental con reembolso de hasta 50% y tope de UF 15 al año · vida para el titular con capital de UF 250'),
    ],
    requisitos=[
        'Empresas con entre 5 y 350 colaboradores.',
        'Pueden ingresar los colaboradores con contrato de trabajo vigente e indefinido; Recursos Humanos los informa en la planilla de suscripción.',
        'Los hijos pueden incorporarse desde el nacimiento si la madre está cubierta por el seguro; si no, desde los 14 días de vida.',
        'La extensión catastrófica requiere evaluación de la compañía; los hijos se mantienen hasta los 24 años si estudian y dependen del titular.',
    ],
    condiciones=[
        'Valor referencial por colaborador; el precio final depende de tu equipo y se informa al cotizar.',
        'Reembolso en línea por web o app, y bonificación inmediata en los prestadores con I-Med.',
        'La cobertura de maternidad aplica a titulares y cónyuges y es proporcional al tiempo transcurrido desde el inicio de la vigencia.',
    ],
    adicionales=[
        'Telemedicina Bupa: videoconsultas de medicina general y especialidad en IntegraMédica con 100% de cobertura (excluye salud mental, nutrición y fonoaudiología; con Isapre se gestiona por reembolso).',
        'Salud digital Blua: monitoreo de signos vitales, programa de entrenamiento y nutrición, evaluador de síntomas, fisioterapia digital y programa Cuida tu mente.',
    ],
    exclusiones=[
        'Según las condiciones generales de las pólizas POL320250069 (salud complementaria y extensión catastrófica) y CAD320250070 (cobertura dental).',
    ],
    ded=None,
    edades=None,
)
