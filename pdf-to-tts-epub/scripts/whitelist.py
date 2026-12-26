"""whitelist.py -- legitimate tokens the bare dictionary flags but that are NOT errors.

Ships with a GENERIC core only (real English words the en_US stem list lacks, common
British spellings, and a few everyday abbreviations). It is meant to GROW per project:
when spell.py flags a correctly-spelled proper noun, place name, or domain term, add it
here and the spell-gate stops re-flagging it. See examples/whitelist-extension-example.py
for how a real project (the Pentagon Papers run) extended this with era names and
diplomatic-cable vocabulary."""

# (a) real English words / compounds the en_US stem list commonly lacks
REAL = """
interagency intergovernmental intragovernmental nongovernmental memoranda briefer briefers
counterinsurgency counterinsurgent counterterror counterterrorism countersubversion
counterproductive nonmilitary paramilitary semimilitary postwar prewar interwar wartime
peacetime nationwide worldwide citywide decisionmaking nationbuilding policymaker policymakers
multifaceted reorganizational deescalate de-escalate reemphasize re-emphasis disinformation
geopolitical sociopolitical politico-military politicomilitary socioeconomic
wellbeing well-being fadeaway drawdown phasedown standdown buildup build-up
oppositionist oppositionists neutralist neutralists revalidated reaffirmed
quasi semi multi non pre post pro anti inter intra trans sub
""".split()

# (b) common British / Commonwealth spellings (frequent in older + non-US documents)
BRITISH = """
amongst whilst labelled labelling travelled travelling focussed signalled signalling
modelling cancelled counselled organisation organised organise realise realised realisation
recognise recognised emphasise emphasised analyse analysed defence offence licence
colour colours coloured behaviour behaviours neighbour neighbours honour honoured honourable
favour favourable favourite labour endeavour vapour rumour armour valour
centre centres theatre theatres metre metres litre fibre sombre calibre manoeuvre
programme programmes catalogue dialogue defence-related sceptical scepticism
practise emphasises criticise criticised mobilise mobilised demobilise stabilise
""".split()

# (c) everyday abbreviations / units the stem list may miss
MISC = """
etc vs ie eg cf approx misc dept govt assn intl natl
a.m. p.m. AM PM USD GDP CEO CFO PhD
https kts
""".split()

# (d) per-project additions go here (proper nouns, place names, domain acronyms) -----
PROJECT = """
NVN DRV CINCPAC GVN JCSM NLF NVA PAVN DPM SNIE DIA LOC CY CJCS OSD ARVN ISA MACV COMUSMACV DDR INR SADEYE SADEYES
TFS ECM NSAM RSM SEACABIN CBU CVA EMBTEL GRC HASC JS NMCC NODIS PACAF RVN USCINCPAC USIB VN SecAF CofS DepCOMUSMACV
SecDef SecNav SecState DepSecDef SpeCat Amb LOCs MIGs SAMs VNese SVNese SEAsia Chicom Chicoms Staff-DIA LOC-related
Bundy Westmoreland Westy Unger Rostow Ronning Komer Katzenbach Starbird McGeorge Warnke Deutch Dobrynin Duan Geyelin
Kaysen Kistiakowsky Krag Luns Moyers Nitze Radhakrishnan Reston Sainteny Souvanna Stennis Wiesner Yarmolinsky
DeGaulle Gaulle Chieu Khanh Pham Thi Minh Tri Quang Trung Dinh Chanh Chiang
Viet Viet-Nam Phuc Gai Pha Campha Bac Dien Doumer Gia Hoa Pathet Drang Bassac Chanchiang Chan-chiang Muong Ranh Tac
Tchepone Thakhek Thon Uong Vien Vinh Xom Glassboro Picatinny Agence France-Presse Rumanians Sino-Soviet Titoist
Japan-Ryukyus-Taiwan-Philippine Sonobuoys Recuperability
escalatory de-escalatory bomblets facto interdictions pencilled callup callups levelled levelling motorable
powerplants reinstitute shockwaves standdowns storages unstruck attrite cancelling chokepoints disenthralled
dispersable emplaced fuzing obligational onwards piecemealing qn quarrelling reclama recuperability regroupees
restriking restruck sizeable spiralling totalling transhipping truckable unattacked unpersuadable unshakeable
unsupplemented vis-a-vis wrapup prepositioned proffered
""".split()

WHITELIST = {w.lower() for w in (REAL + BRITISH + MISC + PROJECT)}
