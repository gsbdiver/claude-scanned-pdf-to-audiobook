"""whitelist-extension-example.py -- how a REAL project filled the PROJECT block.

The shipped scripts/whitelist.py has an empty PROJECT block. When a document is full of
proper nouns, place names, and domain acronyms that are correctly spelled but absent from a
general English dictionary, the spell-gate will flag them in its Capitalized / ALL-CAPS
groups. Adding them here (correct spellings only!) stops the gate re-flagging them, so the
lowercase group -- where genuine OCR errors live -- stands out clearly.

This is the actual style used when the pipeline processed a large set of declassified
Indochina-era government documents. Copy the PATTERN, not these specific words, for your own
document: list only tokens you have confirmed are correct.
"""

# People (surnames as they appear in the documents)
PEOPLE = """
Diem Nhu Thieu Ky Minh Khanh Quat Huong Suu Don Kim
Ho Giap Dong Chinh Thanh
Eisenhower Kennedy Johnson McNamara Rusk Taylor Westmoreland Lodge Harkin Harkins
Bundy Rostow Wheeler Lemnitzer Lansdale Sihanouk Souvanna Phouma
""".split()

# Places
PLACES = """
Vietnam Vietnamese Indochina Indochinese Saigon Hanoi Hue Danang Pleiku
Tonkin Annam Cochinchina Mekong Haiphong Dienbienphu Laos Laotian Cambodia Cambodian
Thailand Thai Cholon Bienhoa Vungtau Camau Quangtri Khesanh
""".split()

# Organizations / acronyms (these mostly land in the ALL-CAPS group)
ORGS = """
MACV COMUSMACV MAAG ARVN VNAF GVN DRV NLF VC PAVN SEATO ICC
JCS JCSM CINCPAC OSD ISA CIA USIA USOM AID USAID NSC NSAM
RVN RVNAF CIDG USMACV
""".split()

# Domain terms the general dictionary lacks but are correctly spelled here
TERMS = """
pacification Vietminh Vietcong montagnard montagnards counterinsurgency
infiltration interdiction defoliation hamlet hamlets neutralization
""".split()

# This is what you would paste into scripts/whitelist.py's PROJECT triple-quoted block:
PROJECT_BLOCK = " ".join(PEOPLE + PLACES + ORGS + TERMS)

# Demonstration that it composes the same way scripts/whitelist.py does:
WHITELIST_ADDITIONS = {w.lower() for w in (PEOPLE + PLACES + ORGS + TERMS)}

if __name__ == "__main__":
    print(f"{len(WHITELIST_ADDITIONS)} project tokens; paste into whitelist.py PROJECT block:\n")
    print(PROJECT_BLOCK)
