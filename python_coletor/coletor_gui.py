import platform
import psutil
import socket
import wmi
import json
import requests
import datetime
import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import subprocess
import hashlib

# --- Configurações da API ---
API_URL = "https://inventario.simplisoft.com.br/api/receber_dados.php"

# --- Dados dos Locais e Setores ---
# (O dicionário gigante de locais_e_setores permanece o mesmo)
locais_e_setores = {
    "SEDUC (Sede Administrativa)": [
        "SEDUC - Secretaria de Educação", "SEDUC - ACG - Chefia de Gabinete", "SEDUC - ACG - AEG - Assessoria Especial do Gabinete", 
        "SEDUC - ACG - AJUR - Assessoria Jurídica", "SEDUC - AJUR - OUV - Ouvidoria", "SEDUC - AJUR - PAS - Processo Administrativo Sancionatório", 
        "SEDUC - ACG - ASTECGAB - Assessoria Técnica", "SEDUC - ACG - CDE - Coordenação de Eventos", "SEDUC - ACG - GCOM - Gerência de Comunicação", 
        "SEDUC - ACG - GCOM - ASCOM - Assessoria de Comunicação", "SEDUC - ACG - GCOM - ASCOM - DES - Design", "SEDUC - ACG - GCOM - ASCOM - IMP - Imprensa", 
        "SEDUC - ADJ - Secretaria Adjunta", "SEDUC - ADJ - SP - Supervisão", "SEDUC - ASSPED - ASSESSORIA PEDAGÓGICA", "SEDUC - CE - Coordenação de Educação", 
        "SEDUC - CS - Comissão de Sindicância", "SEDUC - DAE - Diretoria de Apoio às Escolas", "SEDUC - DAE - ATAE - Acompanhamento Técnico/Administrativo Escolas", 
        "SEDUC - DAE - BAE - BUSCA ATIVA ESCOLAR", "SEDUC - DAE - CCD - Coordenação de Consolidação de Dados", "SEDUC - DAE - CEF - Coordenação de Educação Física", 
        "SEDUC - DAE - CP - Coordenação do Projovem", "SEDUC - DAE - CTAIDO - Comissão Técnica de Analise Interna e de Demandas da Ouvidoria", 
        "SEDUC - DAE - DCE - Demanda Comunidade Escolar", "SEDUC - DAE - GAE - Gerência de Apoio ao Estudante", "SEDUC - DAE - GAE - CRECHES - Creches", 
        "SEDUC - DAE - GAE - NUT - Gerência de Nutrição", "SEDUC - DAE - GAE - NUT - QTNT - Quadro Técnico de Nutrição", "SEDUC - DAE - GAE -ESTUDANTE - ESTUDANTES", 
        "SEDUC - DAE - GPRO - Gerência de Projetos", "SEDUC - DAE - GPRO - APEPESO - Anuência para Projetos de Extensão/Pesquisa e Estágio Supervisionado Obrigatório", 
        "SEDUC - DAE - ITEC - Inspetoria Técnica", "SEDUC - DAE - PETI - Programa Escola em Tempo Integral", "SEDUC - DAE - DIR - Diretora", 
        "SEDUC - DAF - Diretoria Administrativa Financeira", "SEDUC - DAF - AMDLC - Gerência de Almoxarifado, Mecanografia, Depósito, Limpeza e Copa", 
        "SEDUC - DAF - ASDAF - Assessoria Técnica da Diretoria Administrativa Financeira", "SEDUC - DAF - ASDAF - PE - Pessoal", 
        "SEDUC - DAF - ASDAF - PROC - Processos", "SEDUC - DAF - ASDAF - PROC - COT - Cotação", "SEDUC - DAF - ENG - Gerência de Engenharia", 
        "SEDUC - DAF - ENG - SERV - Coordenação de Serviços", "SEDUC - DAF - GAD - Gerência Administrativa", "SEDUC - DAF - GCF - Gerência de Contabilidade e Finanças", 
        "SEDUC - DAF - GEI - Gerência de Estatística e Informática", "SEDUC - DAF - GEI - CAMS - Comissão Auxiliar de Matrículas Sigeduc", 
        "SEDUC - DAF - GEI - CENSO - Censo", "SEDUC - DAF - GEI - CENSO - CFE - Controle de Frequência Escolar", "SEDUC - DAF - GEI - NTM - Núcleo de Tecnologia Municipal", 
        "SEDUC - DAF - GPC - Gerência de Prestação de Contas", "DAF - GPC - SLCC - CGL - Coordenadoria Geral de Licitações", "SEDUC - DAF - CONESC - Conselhos Escolares", 
        "SEDUC - DAF - GRH - Gerência de Recursos Humanos", "SEDUC - DAF - GRH - CGPCCR - Comissão de Gestão do PCCR", "SEDUC - DAF - GRH - CR - COMISSÃO DE READAPTAÇÃO", 
        "SEDUC - DAF - GRH - FOLHA - Recursos Humanos (Folha)", "SEDUC - DAF - GRH - RH - Setor de Recursos Humanos", "SEDUC - DAF - GRH - RH - GAE - Gratificação de Atividades Especiais", 
        "SEDUC - DAF - GT - Gerência de Transporte", "SEDUC - DAF - MSC - Memorial Severino Cabral", "SEDUC - DAF - NPA - Núcleo de Produção Artística", 
        "SEDUC - DEDUC - Coordenadoria de Educação", "SEDUC - DEDUC - CACE - Centro Assistencial da Criança Excepcional", "SEDUC - DEDUC - CAM - Coordenação de Avaliação e Monitoramento", 
        "SEDUC - DEDUC - COEP - Coordenação de Educação Patrimonial", "SEDUC - DEDUC - DESEC - Diretoria de Educação Secretária", "SEDUC - DEDUC - GEINF - Gerência de Ensino Infantil", 
        "SEDUC - DEDUC - GEINF - ADM - Administrativo", "SEDUC - DEDUC - GEINF - BM - Brinquedoteca Municipal", "SEDUC - DEDUC - GEINF - ETPEI - Equipe Técnica Pedagógica da Educação Infantil", 
        "SEDUC - DEDUC - PSE - Programa de Saúde na Escola", "SEDUC - DEDUC - SUP - Gerência de Supervisão", "SEDUC - DTP - Diretoria Técnico Pedagógica", 
        "SEDUC - DTP - ASE - Assistente Social Educacional", "SEDUC - DTP - CACTA - Centro de Atendimento a Crianças com Transtornos de Aprendizagem", 
        "SEDUC - DTP - CEER - Coordenação da Educação Étnico-racial", "SEDUC - DTP - COEA - Coordenação de Educação Ambiental/Programa de Educação Ambiental e Sustentabilidade (Plantar)", 
        "SEDUC - DTP - CPAF - Coord. Pedagógica Anos Finais", "SEDUC - DTP - CPAI - Coordenação Pedagógica dos Anos Iniciais", "SEDUC - DTP - DTPN - PDDE - PDDE INTERATIVO", 
        "SEDUC - DTP - CPCE - Coordenação Projeto Capoeira nas Escolas", "SEDUC - DTP - CPRA - Coordenação do Programa Recomposição da Aprendizagem", 
        "SEDUC - DTP - EDC - Educação do Campo", "SEDUC - DTP - EE - Educação Especial", "SEDUC - DTP - EE - ESV - Educadores Sociais Voluntários", 
        "SEDUC - DTP - EJA - Educação de Jovens e Adultos", "SEDUC - DTP - GEF - Gerência de Ensino Fundamental", "SEDUC - DTP - GEF - CLL - Coordenação do Livro e Literatura", 
        "SEDUC - DTP - GSE - Gerência de Supervisão Escolar", "SEDUC - DTP - NBE - Núcleo Bilíngue de Educação", "SEDUC - DTP - PDG - Pedagogo", 
        "SEDUC - DTP - PDV - Programa Dei Valor", "SEDUC - DTP - PE - Psicólogo Educacional", "SEDUC - GAP - Coordenação do GAP", 
        "SEDUC - MNA - Mobilizador do Núcleo de Adolescentes - Selo UNICEF", "SEDUC - PL - Processos Licitatórios", "SEDUC - SLUNICEF - Selo UNICEF Campina Grande PB"
    ],
    "CEPACS": [
        "SEDUC - DEDUC - CEPACS - Centro Profissionalizante Antônio de Carvalho Souza"
    ],
    "CTE": [
        "SEDUC - DEDUC - CTE - Centro de Tecnologia Educacional"
    ],
    "Unidades Educacionais (Creches e Escolas)": [
        "SEDUC - CREC - CBMA - CM BERCARIO MARIA AMELIA", "SEDUC - CREC - CCDJM - CASA DA CRIANCA DR JOAO MOURA", "SEDUC - CREC - CMACL - CM ALCIDE CARTAXO LOUREIRO",
        "SEDUC - CREC - CMAMR - CM AUREA MOURA RIBEIRO", "SEDUC - CREC - CMAS - CM AMENAIDE SANTOS", "SEDUC - CREC - CMBHG - CM BEATRIZ HAMAD GOMES",
        "SEDUC - CREC - CMCMSC - CM CELIA MARCIA SANTOS CIRNE", "SEDUC - CREC - CMCOTC - CM COTINHA CARVALHO", "SEDUC - CREC - CMEA - CM ELZA ALMEIDA",
        "SEDUC - CREC - CMFA - CM FELIX ARAUJO", "SEDUC - CREC - CMFLR - CM FOLCLORISTA LENIRA RITA GOMES", "SEDUC - CREC - CMGBS - CM GALDINA BARBOSA SILVEIRA",
        "SEDUC - CREC - CMGFP - CM GALBA FARIAS PIMENTEL", "SEDUC - CREC - CMIBS - CM ISABELE BARBOSA DA SILVA", "SEDUC - CREC - CMKS - CM KARINE DA SILVA",
        "SEDUC - CREC - CMLL - CM LOURDES LOUREIRO", "SEDUC - CREC - CMLM - CM LENISE MEDEIROS", "SEDUC - CREC - CMMAS - CM MARINES ALMEIDA DA SILVA",
        "SEDUC - CREC - CMMAS - CM MARIA ALVINA DA SILVA", "SEDUC - CREC - CMMC - CM MARIA CECI", "SEDUC - CREC - CMMECP - CM MARIA EMILIA CORDEIRO PEDROSA",
        "SEDUC - CREC - CMMLC - CM MARIA DE LOURDES CAVALCANTE", "SEDUC - CREC - CMMSGP - CM MARIA SALETE GOMES PINHEIRO", "SEDUC - CREC - CMMTN - CM MARIA TEREZA NEPOMUCENO",
        "SEDUC - CREC - CMNCL - CM NENZINHA CUNHA LIMA", "SEDUC - CREC - CMND - CM NILA DUNDA", "SEDUC - CREC - CMPA - CM PASSINHA AGRA",
        "SEDUC - CREC - CMPGMFL - CM PROFA GITANA MARIA FIGUEIREDO LIRA", "SEDUC - CREC - CMSC - CM SEVERINO CABRAL", "SEDUC - CREC - CMSINC - CM SINHAZINHA CELINO",
        "SEDUC - CREC - CMSM - CM SORAYA MAGNOLIA", "SEDUC - CREC - CMVALC - CM VER ANTONIO LUIZ CABRAL", "SEDUC - CREC - CMVF - CM VANIA FIGUEIREDO",
        "SEDUC - CREC - CMVHOC - CM VIRGILIA HENRIQUES DE OLIVEIRA CARLOS", "SEDUC - CREC - CMVOAD - CM VOVO ADALGISA CESAR DE ALMEIDA", "SEDUC - CREC - CMVOC - CM VOVO CLOTILDE",
        "SEDUC - CREC - CMZG - CM ZEFERINA GAUDENCIO", "SEDUC - CREC - CPEAC - CM ANITA CABRAL", "SEDUC - CREC - CPEAP - CM ANA PAULA",
        "SEDUC - CREC - CPECM - CM CARLA MEDEIROS", "SEDUC - CREC - CPEIGF - CM IZAURA GOMES DE FARIAS", "SEDUC - CREC - CPETG - CM TEREZA GIOIA",
        "SEDUC - CREC - CPEVR - CM VANEUZA RODRIGUES", "SEDUC - CREC - CPEWBCL - CM WALNYZA BORBOREMA CUNHA LIMA", "SEDUC - EC - ACPA - ASSOCIAÇÃO CAMPINENSE DE PAIS DE AUTISTAS",
        "SEDUC - EC - EMMR - ESCOLA MARGARIDA DA MOTA ROCHA - APAE", "SEDUC - EC - INSTC - INSTITUTO DOS CEGOS", "SEDUC - EC - OAPNES-PM - OAPNES – PAPEL MARCHÊ",
        "SEDUC - ER - EMEFAAA - EMEF ANTONIO ALVES DE ARAUJO", "SEDUC - ER - EMEFCSFSA - EMEF CAP SEVERIANO FABIO DA SILVA AMORIM", "SEDUC - ER - EMEFJGF - EMEF JOSE GOMES FILHO",
        "SEDUC - ER - EMEFPLMA - EMEF PROFA LAURA MENEZES DE AMORIM", "SEDUC - ER - EMEIFAT - EMEIF ANTONIO TELHA", "SEDUC - ER - EMEIFAT - EMEIF ALMIRANTE TAMANDARE",
        "SEDUC - ER - EMEIFCCM - EMEIF CICERO CORREIA DE MENESES", "SEDUC - ER - EMEIFGS - EMEIF GABRIEL SOARES", "SEDUC - ER - EMEIFILL - EMEIF INACIO LUIZ DE LIMA",
        "SEDUC - ER - EMEIFIP - EMEIF IRACEMA PIMENTEL", "SEDUC - ER - EMEIFJAR - EMEIF JOSE ANTONIO RODRIGUES", "SEDUC - ER - EMEIFJFM - EMEIF JOAO FRANCISCO DA MOTA",
        "SEDUC - ER - EMEIFLJG - EMEIF LUIS JUVINO GOMES", "SEDUC - ER - EMEIFMJA - EMEIF MANOEL JOAQUIM DE AGUIAR", "SEDUC - ER - EMEIFML - EMEIF MARIA DA LUZ",
        "SEDUC - ER - EMEIFMSAS - EMEIF MARIA SALOME ALVES DOS SANTOS", "SEDUC - ER - EMEIFMSF - EMEIF MANOEL SABINO DE FARIAS", "SEDUC - ER - EMEIFNSPS - EMEIF NOSSA SRA DO PERPETUO SOCORRO",
        "SEDUC - ER - EMEIFPLG - EMEIF PROF LUIZ GIL", "SEDUC - ER - EMEIFPPO - EMEIF PROF PEDRO OTAVIO", "SEDUC - ER - EMEIFSC - EMEIF SAO CLEMENTE",
        "SEDUC - ER - EMEIFSDN - EMEIF SEVERINO DIONISIO DO NASCIMENTO", "SEDUC - ER - EMEIFVAJR - EMEIF VER ANTONIO JOSE RODRIGUES", "SEDUC - ER - EMEISJS - EMEI SEVERINO JOSE DE SOUZA",
        "SEDUC - EU - EMEFANIS - EMEF ANIS TIMANI", "SEDUC - EU - EMEFAOA - EMEF ADV OTAVIO AMORIM", "SEDUC - EU - EMEFAT - EMEF PROF ANISIO TEIXEIRA",
        "SEDUC - EU - EMEFDWSA - EMEF DR WILLIAMS DE SOUZA ARRUDA", "SEDUC - EU - EMEFELR - EMEF ESCRITORA LOURDES RAMALHO", "SEDUC - EU - EMEFFDS - EMEF FREI DAGOBERTO STUCKER",
        "SEDUC - EU - EMEFHGB - EMEF HENRIQUE GUILHERMINO BARBOSA", "SEDUC - EU - EMEFLCAM - EMEF LUIZ CAMBEBA", "SEDUC - EU - EMEFLFGM - EMEF LUCIA DE FATIMA GAYOSO MEIRA",
        "SEDUC - EU - EMEFLP - EMEF LIONS PRATA", "SEDUC - EU - EMEFPANT - EMEF PADRE ANTONINO", "SEDUC - EU - EMEFPLD - EMEF PROFA LUZIA DANTAS",
        "SEDUC - EU - EMEFPMAB - EMEF PROFA MARIA ANUNCIADA BEZERRA", "SEDUC - EU - EMEFPSAV - EMEF PROFA SELMA AGRA VILARIM", "SEDUC - EU - EMEFRJG - EMEF ROMULO JOSE DE GOUVEIA",
        "SEDUC - EU - EMEFSA1 - EMEF SANTO ANTONIO 1", "SEDUC - EU - EMEFSA2 - EMEF SANTO ANTONIO 2", "SEDUC - EU - EMEFTIR - EMEF TIRADENTES",
        "SEDUC - EU - EMEIFAAM - EMEIF APOLONIA AMORIM", "SEDUC - EU - EMEIFAAZ - EMEIF ANA AZEVEDO", "SEDUC - EU - EMEIFACB - EMEIF AMARO DA COSTA BARROS",
        "SEDUC - EU - EMEIFACF - EMEIF AROLDO CRUZ FILHO", "SEDUC - EU - EMEIFADAM - EMEIF ADALGISA AMORIM", "SEDUC - EU - EMEIFAG - EMEIF ALICE GAUDENCIO",
        "SEDUC - EU - EMEIFAGS - EMEIF AGEU GENUINO DA SILVA", "SEDUC - EU - EMEIFAL - EMEIF ANESIO LEAO", "SEDUC - EU - EMEIFAO - EMEIF ALMIRA DE OLIVEIRA",
        "SEDUC - EU - EMEIFCDEA - EMEIF CEAI DR ELPIDIO DE ALMEIDA", "SEDUC - EU - EMEIFCENT - EMEIF CENTENARIO", "SEDUC - EU - EMEIFCGAM - EMEIF CEAI GOV ANTONIO MARIZ",
        "SEDUC - EU - EMEIFCP - EMEIF CRISTINA PROCOPIO", "SEDUC - EU - EMEIFCPP - EMEIF CASSIANO PASCOAL PEREIRA", "SEDUC - EU - EMEIFCV - EMEIF CICERO VIRGINIO",
        "SEDUC - EU - EMEIFDJPA - EMEF CEAI DR JOAO PEREIRA DE ASSIS", "SEDUC - EU - EMEIFDJT - EMEIF DR JOSE TAVARES", "SEDUC - EU - EMEIFDM - EMEIF DEZENOVE DE MARCO",
        "SEDUC - EU - EMEIFDPF - EMEIF DEP PETRONIO FIGUEREDO", "SEDUC - EU - EMEIFDRC - EMEIF DR CHATEAUBRIAND", "SEDUC - EU - EMEIFDSC - EMEIF DR SEVERINO CRUZ",
        "SEDUC - EU - EMEIFELV - EMEIF ESTUDANTE LEONARDO VITORINO GUIMARAES", "SEDUC - EU - EMEIFEP - EMEIF EPITACIO PESSOA", "SEDUC - EU - EMEIFFA - EMEIF FELIX ARAUJO",
        "SEDUC - EU - EMEIFFCL - EMEIF FERNANDO CUNHA LIMA", "SEDUC - EU - EMEIFGACA - EMEIF GUSTAVO ADOLFO CANDIDO ALVES", "SEDUC - EU - EMEIFGLO - EMEIF GERIVALDO LUNA DE OLIVEIRA",
        "SEDUC - EU - EMEIFGM - EMEIF GRACITA MELO", "SEDUC - EU - EMEIFHH - EMEIF HELENO HENRIques", "SEDUC - EU - EMEIFJBR - EMEIF JOSELITA BRASILEIRO",
        "SEDUC - EU - EMEIFJGB - EMEIF JOSE GUILHERMINO BARBOSA", "SEDUC - EU - EMEIFJVL - EMEIF JOSE VIRGINIO DE LIMA", "SEDUC - EU - EMEIFLB - EMEF LILIOSA BARRETO",
        "SEDUC - EU - EMEIFLC - EMEIF LAFAYETE CAVALCANTE", "SEDUC - EU - EMEIFLGS - EMEIF LUIS GOMES DA SILVA", "SEDUC - EU - EMEIFLJA - EMEIF LUIZ JOAQUIM AVELINO",
        "SEDUC - EU - EMEIFLM - EMEIF LINDOLFO MONTENEGRO", "SEDUC - EU - EMEIFMBOR - EMEIF MARIINHA BORBOREMA", "SEDUC - EU - EMEIFMCC - EMEIF MANOEL DA COSTA CIRNE",
        "SEDUC - EU - EMEIFMCO - EMEIF MARIA CANDIDA DE OLIVEIRA", "SEDUC - EU - EMEIFMFM - EMEIF MANOEL FRANCISCO DA MOTTA", "SEDUC - EU - EMEIFMJCS - EMEIF MARIA JOSE DE CARVALHO DE SOUSA",
        "SEDUC - EU - EMEIFMLE - EMEIF MELO LEITAO", "SEDUC - EU - EMEIFMMF - EMEIF MARIA MINERVINA FIGUEIREDO", "SEDUC - EU - EMEIFMS - EMEIF MONSENHOR SALES",
        "SEDUC - EU - EMEIFMVPUQ - EMEIF MARIA DAS VITORIAS PIRES UCHOA QUEIROZ", "SEDUC - EU - EMEIFPAGP - EMEIF POETA ALVARO GUEDES PINHEIRO", "SEDUC - EU - EMEIFPCBO - EMEIF PADRE CORNELIO BOER",
        "SEDUC - EU - EMEIFPECA - EMEIF PROF ERALDO CESAR DE ARAUJO", "SEDUC - EU - EMEIFPEVC - EMEIF PADRE EMIDIO VIANA CORREIA", "SEDUC - EU - EMEIFPFRE - EMEIF PAULO FREIRE",
        "SEDUC - EU - EMEIFPFZB - EMEIF PROFA FRANCISCA ZENA BRASILEIRO", "SEDUC - EU - EMEIFPJAJ - EMEIF PROF JOSE DE ALMEIDA JUNIOR", "SEDUC - EU - EMEIFPK - EMEIF PRESIDENTE KENNEDY",
        "SEDUC - EU - EMEIFPML - EMEIF PROF MAURO LUNA", "SEDUC - EU - EMEIFPNLM - EMEIF PROFA NELY DE LIMA E MELO", "SEDUC - EU - EMEIFRAAS - EMEIF RAIMUNDO ASFORA",
        "SEDUC - EU - EMEIFRDFB - EMEIF ROTARY DR FRANCISCO BRASILEIRO", "SEDUC - EU - EMEIFRSAR - EMEIF RIVANILDO SANDRO ARCOVERDE", "SEDUC - EU - EMEIFRSIM - EMEF ROBERTO SIMONSEN",
        "SEDUC - EU - EMEIFSAF - EMEIF SANTO AFONSO", "SEDUC - EU - EMEIFSC - EMEIF SANDRA CAVALCANTI", "SEDUC - EU - EMEIFSCRUZ - EMEIF STELLITA CRUZ",
        "SEDUC – EU – CEAA - CLINICA-ESCOLA DO AUTISMO-AFETO"
    ]
}

def get_gpu_info():
    """Obtém informações detalhadas da(s) placa(s) de vídeo usando WMI."""
    gpus = []
    try:
        c = wmi.WMI()
        for gpu in c.Win32_VideoController():
            
            # --- LÓGICA DE CORREÇÃO DO OVERFLOW DA VRAM ---
            vram_bytes = int(gpu.AdapterRAM) if gpu.AdapterRAM else 0
            
            # Corrige o bug de overflow para valores negativos (comuns em placas de 2GB e 4GB)
            if vram_bytes < 0:
                vram_bytes += 2**32  # Adiciona 2^32 para obter o valor positivo correto
            # --- FIM DA LÓGICA DE CORREÇÃO ---

            gpus.append({
                'modelo': gpu.Name,
                'memoria_vram_gb': round(vram_bytes / (1024**3), 2), # Usa o valor corrigido
                'driver_version': gpu.DriverVersion,
                'resolucao': f"{gpu.CurrentHorizontalResolution}x{gpu.CurrentVerticalResolution}" if gpu.CurrentHorizontalResolution else "N/A"
            })
    except Exception as e:
        print(f"Erro ao obter info da GPU: {e}")
    return gpus

def get_ram_info():
    """Obtém informações de cada módulo de RAM (pente) usando WMI."""
    ram_modules = []
    try:
        # Tabela de tradução para tipo de memória
        memory_type_dict = {
            20: "DDR", 21: "DDR2", 24: "DDR3", 26: "DDR4", 30: "DDR5"
        }
        c = wmi.WMI()
        for module in c.Win32_PhysicalMemory():
            mem_type_code = getattr(module, 'SMBIOSMemoryType', 0)
            ram_modules.append({
                'fabricante': getattr(module, 'Manufacturer', 'N/A'),
                'tamanho_gb': round(int(module.Capacity) / (1024**3), 2) if module.Capacity else 0,
                'frequencia_mhz': getattr(module, 'Speed', 'N/A'),
                'tipo': memory_type_dict.get(mem_type_code, 'Desconhecido'),
                'part_number': getattr(module, 'PartNumber', 'N/A').strip()
            })
    except Exception as e:
        print(f"Erro ao obter info da RAM: {e}")
    return ram_modules

def get_disk_info_powershell():
    """Usa PowerShell para obter informações detalhadas dos discos, incluindo tipo (SSD/HDD/Pendrive/NVMe)."""
    startupinfo = subprocess.STARTUPINFO()
    startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
    
    command = "Get-PhysicalDisk | Select-Object Model,SerialNumber,MediaType,BusType,@{Name='SizeGB';Expression={[math]::Round($_.Size / 1GB, 2)}} | ConvertTo-Json"
    
    try:
        result = subprocess.run(
            ["powershell", "-Command", command],
            capture_output=True,
            text=True,
            check=True,
            startupinfo=startupinfo,
            encoding='utf-8'
        )
        disks_data = json.loads(result.stdout)
        
        if not isinstance(disks_data, list):
            disks_data = [disks_data]

        formatted_disks = []
        for disk in disks_data:
            bus_type = disk.get('BusType', '').upper()
            media_type = disk.get('MediaType') # Pode ser um número (3) ou um texto ("SSD")
            
            disk_type = "Desconhecido" # Valor padrão
            
            # --- LÓGICA DE DETECÇÃO FINAL E CORRIGIDA ---
            if bus_type == 'USB':
                disk_type = "Pendrive"
            elif bus_type == 'NVME':
                disk_type = "SSD NVMe"
            # Verifica se o MediaType é o número 3 OU o texto "SSD"
            elif media_type == 3 or str(media_type).upper() == 'SSD':
                disk_type = "SSD"
            # Verifica se o MediaType é o número 4 OU o texto "HDD"
            elif media_type == 4 or str(media_type).upper() == 'HDD':
                disk_type = "HDD"
            # --- FIM DA LÓGICA CORRIGIDA ---

            formatted_disks.append({
                'modelo': disk.get('Model', 'N/A').strip(),
                'tamanho_gb': disk.get('SizeGB', 0),
                'serial': disk.get('SerialNumber', 'N/A').strip(),
                'tipo': disk_type
            })
        return formatted_disks
    except Exception as e:
        print(f"Erro ao executar PowerShell para obter info de disco: {e}")
        return []

# --- NOVA FUNÇÃO PARA GERAR ID ÚNICO ---

def gerar_identificador_unico():
    """
    Gera um ID de hardware único para a máquina em cascata.
    Prioridade 1: UUID do Sistema
    Prioridade 2: Serial da Placa-Mãe
    Prioridade 3: ID do Processador
    """
    try:
        c = wmi.WMI()
        
        # Prioridade 1: UUID do Sistema
        try:
            system_uuid = c.Win32_ComputerSystemProduct()[0].UUID
            if system_uuid and system_uuid != "00000000-0000-0000-0000-000000000000":
                return system_uuid.strip()
        except Exception: pass
            
        # Prioridade 2: Serial da Placa-Mãe
        try:
            serial_mb = c.Win32_BaseBoard()[0].SerialNumber.strip()
            if serial_mb and "to be filled" not in serial_mb.lower() and len(serial_mb) > 5:
                return serial_mb
        except Exception: pass
            
        # Prioridade 3: ID do Processador
        try:
            cpu_id = c.Win32_Processor()[0].ProcessorId.strip()
            if cpu_id:
                return cpu_id
        except Exception: pass
            
    except Exception as e:
        print(f"Erro geral ao tentar gerar ID base: {e}")

    return None


# --- ATUALIZAÇÃO DA FUNÇÃO PRINCIPAL DE COLETA ---
def get_system_info():
    """Função principal de coleta de dados."""
    info = {}
    
    hostname = socket.gethostname()
    info['hostname'] = hostname
    
    # 1. Gera a base do identificador de hardware
    id_base_hardware = gerar_identificador_unico()
    
    if id_base_hardware:
        # 2. Cria a string composta
        string_composta = f"{id_base_hardware}-{hostname}"
        # 3. Gera o hash SHA256 para criar um ID final, de tamanho fixo
        id_final_hasheado = hashlib.sha256(string_composta.encode('utf-8')).hexdigest()
        info['placa_mae_serial'] = id_final_hasheado
    else:
        # Fallback caso nenhum ID de hardware seja encontrado
        info['placa_mae_serial'] = None

    # Coleta outras informações
    info['memoria_total_gb'] = round(psutil.virtual_memory().total / (1024**3), 2)
    info['cpu_nucleos_fisicos'] = psutil.cpu_count(logical=False)
    info['data_coleta'] = datetime.datetime.now().isoformat()
    
    # Coleta detalhada com WMI
    try:
        c = wmi.WMI()
        info['sistema_operacional'] = c.Win32_OperatingSystem()[0].Caption.strip()
        info['cpu_modelo'] = c.Win32_Processor()[0].Name.strip()
        info['placa_mae_modelo'] = c.Win32_BaseBoard()[0].Product.strip()
    except Exception as e:
        print(f"Erro ao obter detalhes (OS/CPU/MB Modelo) via WMI: {e}")
        # Preenche com fallbacks se WMI falhar
        if 'sistema_operacional' not in info: info['sistema_operacional'] = f"{platform.system()} {platform.release()}"
        if 'cpu_modelo' not in info: info['cpu_modelo'] = platform.processor()
        if 'placa_mae_modelo' not in info: info['placa_mae_modelo'] = "N/A"

    info['placas_de_video'] = get_gpu_info()
    info['modulos_ram'] = get_ram_info()
    info['discos'] = get_disk_info_powershell()
    
    return info


# O resto do arquivo (send_data_to_api, class ColetorApp, etc.) permanece praticamente igual,
# exceto pela forma como os dados são exibidos na janela. O código abaixo já inclui essa atualização.

# (A função send_data_to_api permanece a mesma)
def send_data_to_api(data, status_callback):
    try:
        response = requests.post(API_URL, json=data, timeout=15)
        response.raise_for_status()
        result = response.json()
        status_callback(f"Sucesso: {result.get('mensagem', 'Dados enviados.')}", "green")
        return True
    except requests.exceptions.RequestException as e:
        status_callback(f"Erro de Conexão: Não foi possível conectar ao servidor. {e}", "red")
    except Exception as e:
        status_callback(f"Erro inesperado: {e}", "red")
    return False

class ColetorApp:
    def __init__(self, master):
        # A inicialização da janela e dos campos de usuário permanece a mesma
        self.master = master
        master.title("Coletor de Inventário de TI")
        master.geometry("800x700")

        style = ttk.Style()
        style.theme_use('clam')

        main_frame = ttk.Frame(master, padding="10 10 10 10")
        main_frame.pack(fill=tk.BOTH, expand=True)

        title_label = ttk.Label(main_frame, text="Coletor de Dados de Hardware", font=("Arial", 16, "bold"))
        title_label.pack(pady=10)

        user_frame = ttk.LabelFrame(main_frame, text="Informações do Usuário", padding="10 10 10 10")
        user_frame.pack(fill=tk.X, pady=10)

        ttk.Label(user_frame, text="Nome Completo:").grid(row=0, column=0, sticky="w", pady=5)
        self.entry_nome = ttk.Entry(user_frame, width=50)
        self.entry_nome.grid(row=0, column=1, sticky="ew", pady=5)

        ttk.Label(user_frame, text="Local:").grid(row=1, column=0, sticky="w", pady=5)
        self.combo_local = ttk.Combobox(user_frame, values=list(locais_e_setores.keys()))
        self.combo_local.grid(row=1, column=1, sticky="ew", pady=5)
        self.combo_local.bind("<<ComboboxSelected>>", self.update_setores_options)

        ttk.Label(user_frame, text="Setor:").grid(row=2, column=0, sticky="w", pady=5)
        self.combo_setor = ttk.Combobox(user_frame, state="disabled")
        self.combo_setor.grid(row=2, column=1, sticky="ew", pady=5)

        ttk.Label(user_frame, text="Endereço (Opcional):").grid(row=3, column=0, sticky="w", pady=5)
        self.entry_endereco = ttk.Entry(user_frame, width=50)
        self.entry_endereco.grid(row=3, column=1, sticky="ew", pady=5)
        
        user_frame.grid_columnconfigure(1, weight=1)

        collected_frame = ttk.LabelFrame(main_frame, text="Dados de Hardware Coletados", padding="10 10 10 10")
        collected_frame.pack(fill=tk.BOTH, expand=True, pady=10)

        self.collected_data_text = scrolledtext.ScrolledText(collected_frame, wrap=tk.WORD, width=70, height=15, font=("Consolas", 9))
        self.collected_data_text.pack(fill=tk.BOTH, expand=True)
        self.collected_data_text.config(state=tk.DISABLED)

        self.send_button = ttk.Button(main_frame, text="Enviar Dados para o Inventário", command=self.process_and_send_data, style="Accent.TButton")
        self.send_button.pack(pady=15)
        style.configure("Accent.TButton", font=("Arial", 10, "bold"))


        self.status_label = ttk.Label(main_frame, text="Status: Pronto para coletar.", foreground="blue", font=("Arial", 9))
        self.status_label.pack(pady=5)

        master.after(100, self.start_hardware_collection)

    def update_setores_options(self, event):
        selected_local = self.combo_local.get()
        setores = locais_e_setores.get(selected_local, [])
        self.combo_setor['values'] = setores
        self.combo_setor.config(state="normal") 
        if setores:
            self.combo_setor.set("") 
            self.combo_setor.focus()
        else:
            self.combo_setor.set("")
            self.combo_setor.config(state="disabled")

    def update_status(self, message, color="black"):
        self.status_label.config(text=f"Status: {message}", foreground=color)

    def start_hardware_collection(self):
        self.update_status("Coletando dados de hardware...", "blue")
        self.master.update_idletasks()
        hardware_data = get_system_info()
        self.full_hardware_data = hardware_data
        
        # --- ATUALIZADO: Formatação para exibir os novos dados ---
        display_data = f"Hostname: {hardware_data.get('hostname')}\n"
        display_data += f"Sistema Operacional: {hardware_data.get('sistema_operacional')}\n"
        display_data += f"CPU: {hardware_data.get('cpu_modelo')}\n"
        display_data += f"Memória RAM Total: {hardware_data.get('memoria_total_gb')} GB\n"
        
        display_data += "\nMódulos de RAM:\n"
        if not hardware_data.get('modulos_ram'):
            display_data += "  - Detalhes não encontrados.\n"
        for i, ram in enumerate(hardware_data.get('modulos_ram', [])):
            display_data += f"  - Pente {i+1}: {ram['tamanho_gb']} GB {ram['tipo']} @ {ram['frequencia_mhz']} MHz\n"

        display_data += "\nPlaca(s) de Vídeo:\n"
        if not hardware_data.get('placas_de_video'):
            display_data += "  - Nenhuma placa de vídeo dedicada encontrada.\n"
        for i, gpu in enumerate(hardware_data.get('placas_de_video', [])):
            display_data += f"  - GPU {i+1}: {gpu['modelo']} ({gpu['memoria_vram_gb']} GB VRAM)\n"
            
        display_data += "\nDiscos:\n"
        if not hardware_data.get('discos'):
            display_data += "  - Nenhum disco físico encontrado.\n"
        for i, disk in enumerate(hardware_data.get('discos', [])):
            display_data += f"  - Disco {i+1}: {disk['modelo']} ({disk['tamanho_gb']} GB) - Tipo: {disk['tipo']}\n"
        
        self.collected_data_text.config(state=tk.NORMAL)
        self.collected_data_text.delete(1.0, tk.END)
        self.collected_data_text.insert(tk.END, display_data)
        self.collected_data_text.config(state=tk.DISABLED)
        self.update_status("Dados coletados. Preencha as informações do usuário e envie.", "blue")
        self.send_button.config(state=tk.NORMAL)

    def process_and_send_data(self):
        self.send_button.config(state=tk.DISABLED)
        self.update_status("Validando dados...", "orange")
        # --- VALIDAÇÃO DE NÚMERO DE SÉRIE ---
        identificador_unico = self.full_hardware_data.get('placa_mae_serial')
        if not identificador_unico:
            messagebox.showerror("Erro Crítico", "Não foi possível gerar um identificador de hardware único para esta máquina (Serial da Placa-Mãe, CPU ou Disco). O envio foi cancelado.")
            self.send_button.config(state=tk.NORMAL)
            self.update_status("Envio falhou: Identificador de hardware não encontrado.", "red")
            return
        
        self.update_status("Enviando dados...", "orange")
        user_info = {
            'usuario_nome': self.entry_nome.get().strip(),
            'usuario_local': self.combo_local.get(),
            'usuario_setor': self.combo_setor.get(),
            'usuario_endereco': self.entry_endereco.get().strip()
        }
        if not all([user_info['usuario_nome'], user_info['usuario_local'], user_info['usuario_setor']]):
            messagebox.showwarning("Atenção", "Por favor, preencha Nome, Local e Setor.")
            self.send_button.config(state=tk.NORMAL)
            self.update_status("Envio cancelado: Campos obrigatórios não preenchidos.", "red")
            return
        
        # O nome do campo no JSON enviado para a API foi alterado para corresponder ao novo nome da coluna
        final_data = {
            **self.full_hardware_data, 
            **user_info,
            'gpu_info': self.full_hardware_data.get('placas_de_video', []),
            'ram_info': self.full_hardware_data.get('modulos_ram', [])
        }

        if send_data_to_api(final_data, self.update_status):
            messagebox.showinfo("Sucesso", "Dados do inventário enviados com sucesso!")
            self.send_button.config(text="Dados Enviados!", state=tk.DISABLED)
        else:
            self.send_button.config(state=tk.NORMAL)

if __name__ == "__main__":
    root = tk.Tk()
    app = ColetorApp(root)
    root.mainloop()