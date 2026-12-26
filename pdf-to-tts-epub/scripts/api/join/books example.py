"""books.py of Pentagon Papers V.B.3 III, IV and V.B.4: what the scripts for document volumes must know. Lies in the working folder."""
LIST={"V-B-3c":range(5,20),"V-B-3d":range(5,15),"V-B-4-Book-I":range(6,28)}                    # scan pages of the volume's own list of documents
# page numbers of the volume -> scan pages: from scan page a on, volume page - offset = scan page
OFF={"V-B-3c":[(5,655),(206,654),(392,653)],"V-B-3d":[(5,1041),(58,1040),(74,1039),(145,1038),(212,1037),(320,1036)],"V-B-4-Book-I":[(4,-28),(87,-29)],"V-B-4-Book-II":[(4,399),(124,398)]}
START={("V-B-4-Book-I",1):29,("V-B-4-Book-I",22):207}
LISTED={"V-B-4-Book-I":("V-B-4-Book-I",1,54),"V-B-4-Book-II":("V-B-4-Book-I",55,95)}               # whose list, first and last number
PART={"V-B-3c":"V.B.3, Volume III, August 1954 to March 1956","V-B-3d":"V.B.3, Volume IV, May 1956 to January 1961","V-B-4-Book-I":"V.B.4, Book I, the Kennedy administration, January to December 1961","V-B-4-Book-II":"V.B.4, Book II, the Kennedy administration, 1962 and 1963"}
CFGV={
"V-B-3c":dict(id="5.B.3 Vol III",file="5.B.3 Vol III (Internal Documents, Eisenhower, Geneva Accords to 15 March 1956)",title="Justification of the War, Internal Documents: The Eisenhower Administration, Volume III, Geneva Accords to March 1956",by="month"),
"V-B-3d":dict(id="5.B.3 Vol IV",file="5.B.3 Vol IV (Internal Documents, Eisenhower, 1956 French Withdrawal to 1960)",title="Justification of the War, Internal Documents: The Eisenhower Administration, Volume IV, 1956 to January 1961",by="year"),
"V-B-4-Book-I":dict(id="5.B.4 Book I",file="5.B.4 Book I (Internal Documents, The Kennedy Administration)",title="Justification of the War, Internal Documents: The Kennedy Administration, Book I, 1961",by="month"),
"V-B-4-Book-II":dict(id="5.B.4 Book II",file="5.B.4 Book II (Internal Documents, The Kennedy Administration)",title="Justification of the War, Internal Documents: The Kennedy Administration, Book II, 1962-1963",by="year")}
