# python3 example-book-5.B.1.py book.json: writes the plan of V.B.1 for join_docs.py (kept as Python so that quotation marks need no escapes)
import json, sys
B = {
 "title": "Justification of the War, Internal Documents: The Roosevelt Administration, 1940-1945",
 "intro": "Part V.B.1 of the Pentagon Papers, the Defense Department's internal history of the Vietnam War: thirty-eight documents on Indochina from the Roosevelt years, August 1940 to April 1945, in order of date. The summary under each heading is the study's own, taken from its list of documents. The word Omission in brackets marks a passage that the study's copy leaves out.",
 "body": "4,13-15,17-28,30,32-40,42-60,62-89", "contents": "6-11", "loose": [17], "omit": "[Omission.]",
 "parts": [], "notes": {}, "heads": {}, "signs": {}, "fixes": {}, "skip": [], "everywhere": []
}
P = B["parts"]
def d(h, at=None, **k): P.append({"h": h, **({"at": at} if at else {}), **k})
d("## Foreword", "4.0")
# ------------------------------------------------------------------ 1940
d("## 1940")
d("### Document 1. Memorandum, Dunn to Welles, August 6, 1940", "13.1", sum="1", cut=" Memorandum by Mr. Dunn (Political Adviser) to Under Secretary Welles, 6 August 1940",
  lead="The Adviser on Political Relations (Dunn) to the Under Secretary of State (Welles). Washington, August 6, 1940. Strictly confidential.")
d("### Document 2. Telegram 293, Welles to Ambassador Grew in Tokyo, August 6, 1940", "15.1", sum="2", cut=" Welles 293 to Tokyo, 6 August 1940",
  lead="The Acting Secretary of State to the Ambassador in Japan (Grew). Telegram 293, paraphrase. Washington, August 6, 1940, 1 p.m.")
# ------------------------------------------------------------------ 1941
d("## 1941")
d("### Fragment printed before Document 3", "17.0", quote=True, also="fragment printed", before="[The printed page on which Document 3 begins opens with the end of another memorandum. The study does not list it, and its author and date are not on the page.]")
d("### Document 3. Two memoranda by Cecil W. Gray, July 24 and 25, 1941", None, sum="3", cut=" Two memoranda by Mr. Cecil Gray, 24 and 25 July 1941", also="w")
d("#### Memorandum of July 24, 1941", "17.1", lead="Memorandum by Mr. Cecil W. Gray, Assistant to the Secretary of State. Washington, July 24, 1941.")
d("#### Memorandum of July 25, 1941", "19.1", lead="Memorandum by Mr. Cecil W. Gray, Assistant to the Secretary of State. Washington, July 25, 1941. Excerpts from Secretary Hull's remarks in telephone conversation with Acting Secretary Welles on July 25, 1941.")
d("### Document 4. Memorandum by Welles of a conversation between Roosevelt and the Japanese Ambassador, July 24, 1941", "21.1", sum="4", cut=" Memorandum by Sumner Welles of conversation between Roosevelt and the Japanese Ambassador, 24 July 1941",
  lead="Memorandum by the Acting Secretary of State. Washington, July 24, 1941.")
d("### Document 5. State Department press release, August 2, 1941", "24.1", sum="5", cut=" State Department press release, 2 August 1941",
  lead="Press release issued by the Department of State on August 2, 1941.")
d("### Document 6. Outline of a proposed agreement, Hull to Ambassador Nomura, November 26, 1941", "26.1", sum="6", cut=" Cordell Hull to Ambassador Nomura (Japan), 26 November 1941",
  lead="Document handed by the Secretary of State to the Japanese Ambassador (Nomura) on November 26, 1941. Strictly confidential, tentative and without commitment. Outline of proposed basis for agreement between the United States and Japan.")
B["heads"]["26"] = {"SECTION II": "Section II. Steps to be taken by the Government of the United States and by the Government of Japan.", "STEPS TO BE TAKEN BY THE GOVERNMENT OF THE UNITED STATES AND BY THE GOVERNMENT OF JAPAN.": ""}
d("### Document 7. Message, Roosevelt to Emperor Hirohito, December 6, 1941", "27.1", sum="7", cut=" Message from Roosevelt to Hirohito, 6 December 1941",
  lead="President Roosevelt to Emperor Hirohito of Japan. Washington, December 6, 1941.")
# ------------------------------------------------------------------ 1942
d("## 1942")
d("### Document 8. Extract from a letter, Robert D. Murphy to General Giraud, November 2, 1942", "30.1", sum="8", cut=" Letter from Mr. Murphy to General Giraud, 2 November 1942.",
  lead="Extract from letter of Robert D. Murphy to General Henri Giraud. November 2, 1942.")
# ------------------------------------------------------------------ 1943
d("## 1943")
d("### Document 9. Seven papers on the proposed entry of Chinese troops into Indochina, October 20 to December 13, 1943", None, sum="9", also="papers seven consideration of proposed entry of chinese troops into indochina october 20 december 13 1943")
d("#### Document 9A. Memorandum, French Committee of National Liberation to the Department of State, October 20, 1943", "32.1", sum="9a", cut=" M. Henri Hoppenot memorandum to Mr. Adolf Berle, Assistant Secretary of State, 20 October 1943",
  lead="Consideration of proposed entry of Chinese troops into Indochina to combat Japanese forces in that colony. The Washington Delegation of the French Committee of National Liberation to the Department of State. Handed on October 21 to the Assistant Secretary of State (Berle) by Henri Hoppenot, Delegate of the French Committee of National Liberation. Translation. Washington, October 20, 1943. Memorandum.")
d("#### Document 9B. Memorandum of conversation by Assistant Secretary Berle, October 21, 1943", "33.1", sum="9b", cut=" Memorandum of Conversation by Mr. Berle, 21 October 1943",
  lead="Memorandum of conversation, by the Assistant Secretary of State (Berle). Washington, October 21, 1943.")
d("#### Document 9C. Memorandum, Berle to Stettinius, October 22, 1943", "34.1", sum="9c", cut=" Memorandum by Berle to Stettinius, 22 October 1943",
  lead="Memorandum by the Assistant Secretary of State (Berle) to the Under Secretary of State (Stettinius). Washington, October 22, 1943.")
d("#### Document 9D. Memorandum, John Carter Vincent to Berle, November 2, 1943", "35.1", sum="9d", cut=" Memorandum by Vincent to Berle, 2 November 1943",
  lead="Memorandum by the Assistant Chief of the Division of Far Eastern Affairs (Vincent) to the Assistant Secretary of State (Berle). Initialed by the Chief of the Division of Far Eastern Affairs (Ballantine). Washington, November 2, 1943.")
d("#### Document 9E. Memorandum, Stettinius to Roosevelt, November 8, 1943", "36.1", sum="9e", cut=" Memorandum by Stettinius to President Roosevelt, 8 November 1943",
  lead="Memorandum by the Acting Secretary of State to President Roosevelt. Washington, November 8, 1943.")
d("#### Document 9F. Memorandum, Roosevelt to Stettinius, November 9, 1943", "36.2", sum="9f", cut=" Memorandum by President Roosevelt to Stettinius, 9 November 1943",
  lead="Memorandum by President Roosevelt to the Acting Secretary of State. Washington, November 9, 1943.")
d("#### Document 9G. Letter, Hoppenot to Berle, December 13, 1943", "37.1", sum="9g", cut=" Letter from M. Hoppenot to Berle, 13 December 1943",
  lead="The Delegate of the French Committee of National Liberation (Hoppenot) to the Assistant Secretary of State (Berle). Translation. No. 759. Washington, December 13, 1943.")
d("### Document 10. Tehran Conference: conversation between Roosevelt and Stalin, November 28, 1943", "39.1", sum="10", cut=" Extract from Tehran Conference, 28 November 1943",
  lead="Tehran Conference. Extract from memorandum of conversation between President Roosevelt and Marshal Stalin, November 28, 1943, 3 p.m. Secret.")
# ------------------------------------------------------------------ 1944
d("## 1944")
d("### Document 11. Memorandum, Hull to Roosevelt, January 14, 1944", "42.1", sum="11", cut=", 14 January 1944",
  lead="Discussions regarding the future status of French Indo-China and French participation in its liberation from Japanese occupation. Memorandum by the Secretary of State to President Roosevelt. Washington, January 14, 1944.")
d("#### Enclosure 1. United States position with respect to French territory after the war", "43.1", lead="January 7, 1944.")
d("#### Enclosure 2. British position with respect to French territory after the war", "45.1", lead="January 7, 1944.")
d("### Document 12. Memorandum, Roosevelt to Hull, January 24, 1944", "46.1", sum="12", cut=" Memorandum by Roosevelt to Secretary of State, 24 January 1944",
  lead="Memorandum by President Roosevelt to the Secretary of State. Washington, January 24, 1944.", also="hull")
d("### Document 13. Memorandum, Stettinius to Roosevelt, February 17, 1944", "47.1", sum="13", cut=" Memorandum by Stettinius to Roosevelt, 17 February 1944",
  lead="Memorandum by the Under Secretary of State (Stettinius) to President Roosevelt. Washington, February 17, 1944.")
d("### Document 14. Memorandum for Mr. Grew, Division of Far Eastern Affairs, July 10, 1944", "48.1", sum="14", cut=" Memorandum by Mr. Grew, Far East Affairs, 10 July 1944",
  lead="Department of State, Division of Far Eastern Affairs. July 10, 1944. Secret. To Mr. Grew. Subject: Views of the President with respect to Indochina.")
d("### Document 15. Memorandum, Hull to Roosevelt, August 26, 1944", "50.1", sum="15", cut=" Memorandum by Hull to Roosevelt, 26 August 1944",
  lead="Memorandum by the Secretary of State to President Roosevelt. Washington, August 26, 1944.")
d("### Document 16. Memorandum, Roosevelt to Hull, August 28, 1944", "51.1", sum="16", cut=" Memorandum by Roosevelt to Hull, 28 August 1944",
  lead="Memorandum by President Roosevelt to the Secretary of State. Washington, August 28, 1944.")
d("### Document 17. Memorandum, Hull to Roosevelt, October 10, 1944", "51.2", sum="17", cut=" Memorandum by Hull to Roosevelt, 10 October 1944",
  lead="Memorandum by the Secretary of State to President Roosevelt. Washington, October 10, 1944. French participation in liberation of Indochina.")
d("### Document 18. Memorandum, Hull to Roosevelt, October 13, 1944", "52.1", sum="18", cut=" Memorandum by Hull to Roosevelt, 13 October 1944",
  lead="Memorandum by the Secretary of State to President Roosevelt. Washington, October 13, 1944.")
d("### Document 19. Memorandum, Roosevelt to Hull, October 16, 1944", "53.1", sum="19", cut=" Memorandum by Roosevelt to Hull, 16 October 1944",
  lead="Memorandum by President Roosevelt to the Secretary of State. Washington, October 16, 1944.")
d("### Document 20. Memorandum by H. Freeman Matthews, Office of European Affairs, November 2, 1944", "53.2", sum="20", cut=" Memorandum by H. F. Matthews, Office of European Affairs, 2 November 1944",
  lead="Memorandum by the Deputy Director of the Office of European Affairs (Matthews). Addressed to the Deputy Director of the Office of Far Eastern Affairs (Ballantine) and to the Chief of the Division of Southwest Pacific Affairs (Moffat). Washington, November 2, 1944.", also="h freeman")
d("### Document 21. Memorandum, Stettinius to Roosevelt, November 2, 1944", "54.1", sum="21", cut=" Memorandum by Hull to Roosevelt, 2 November 1944",
  lead="Memorandum by the Under Secretary of State (Stettinius) to President Roosevelt. Washington, November 2, 1944. Indochina.")
d("#### Annex. Recent developments in relation to Indochina", "54.2", lead="Washington, November 2, 1944.")
d("### Document 22. Memorandum, Roosevelt to Stettinius, November 3, 1944", "56.1", sum="22", cut=" Memorandum by Roosevelt to Stettinius, 3 November 1944",
  lead="Memorandum by President Roosevelt to the Under Secretary of State (Stettinius). Washington, November 3, 1944.")
d("### Document 23. Telegram 316, Ambassador Caffery in Paris to the Secretary of State, November 4, 1944", "56.2", sum="23", cut=" Caffery 316 to Hull, 4 November 1944",
  lead="The Ambassador in France (Caffery) to the Secretary of State. Telegram 316. Paris, November 4, 1944, 1 p.m.; received 2:37 p.m.")
d("### Document 24. Letter, Lord Halifax to Stettinius, November 23, 1944", "57.1", sum="24", cut=" Halifax letter to Stettinius, 23 November 1944",
  lead="The British Ambassador (Halifax) to the Under Secretary of State (Stettinius). Washington, November 23, 1944.", also="lord")
d("#### Annex. Aide-mémoire, the British Embassy to the Department of State, November 22, 1944", "57.2", lead="The British Embassy to the Department of State. Aide-mémoire. Washington, 22 November, 1944.", also="washington 22 1944")
d("### Document 25. Memorandum, Stettinius to Roosevelt, December 27, 1944", "59.1", sum="25", cut=" Memorandum by Stettinius to Roosevelt, 27 December 1944",
  lead="Memorandum by the Secretary of State to President Roosevelt. Washington, December 27, 1944.")
# ------------------------------------------------------------------ 1945
d("## 1945")
d("### Document 26. Extract from the Stettinius diary, January 1, 1945", "62.1", sum="26", cut=" Extract from Stettinius diary, 1 January 1945", lead="Extract from Stettinius diary.")
d("### Document 27. Memorandum of conversation, Stettinius and Lord Halifax, January 2, 1945", "63.1", sum="27", cut=" Memorandum of Conversation, Stettinius-Halifax, 2 January 1945",
  lead="Department of State, memorandum of conversation. January 2, 1945. Top secret. Subject: French Indo-China. Participants: The Secretary; Lord Halifax.")
d("### Document 28. Letter, Secretary of War Stimson to the Secretary of State, January 2, 1945", "64.1", sum="28", cut=" Stimson letter to Stettinius, 2 January 1945",
  lead="War Department, Washington, D.C. January 2, 1945. Top secret. The Honorable, the Secretary of State.")
d("### Document 29. Telegram 118, Ambassador Harriman in Moscow to the Secretary of State, January 13, 1945", "65.1", sum="29", cut=" Harriman (Moscow) 118 to Stettinius, 13 January 1945",
  lead="Department of State, incoming telegram. Moscow via Army. Telegram 118, dated January 13, 1945, 4 p.m.; received 3:30 a.m., 14th. This telegram must be closely paraphrased before being communicated to anyone. Secret. To the Secretary of State, Washington.")
d("### Document 30. Telegram 177, Ambassador Hurley in Chungking to the Secretary of State, February 6, 1945", "75.1", sum="30", cut=" Hurley 177 to Stettinius, 6 February 1945",
  lead="The Ambassador in China (Hurley) to the Secretary of State. Telegram 177. Chungking, February 6, 1945, 2 p.m.; received 2:25 p.m.")
d("### Document 31. Yalta Conference: conversation between Roosevelt and Stalin, February 8, 1945", "76.1", sum="31", cut=" Extract of Roosevelt-Stalin Yalta Conversations, 8 February 1945",
  lead="Yalta Conference. Extract from memorandum of conversation between President Roosevelt and Marshal Stalin, Livadia Palace, February 8, 1945, 3:45 p.m. Top secret.")
d("### Document 32. Despatch 111, Ambassador Hurley in Chungking to the Secretary of State, January 31, 1945", None, sum="32", cut=" Hurley despatch 111 to Stettinius, 31 January 1945 (State Department 14 February 1945).", also="ambassador chungking state")
d("#### Covering note, Division of European Affairs, February 14, 1945", "77.1", lead="Department of State, Division of European Affairs. February 14, 1945. To Mr. Culbertson, Mr. Hickerson, Mr. Dunn.")
d("#### Despatch 111, Hurley to the Secretary of State, January 31, 1945", "78.1", lead="Chungking, China, January 31, 1945. Top secret. No. 111. Subject: Position of French Provisional Government in regard to Indochina. The Honorable the Secretary of State, Washington, D.C.")
d("#### Enclosure. Note of the French Embassy in China, January 20, 1945", "80.1", lead="Enclosure to Despatch No. 111, dated January 31, 1945, from the American Embassy, Chungking, China. Provisional Government of the French Republic, French Embassy in China. Tchongking, 20th January 1945. Confidential. Note.", also="provisional government of the french republic french embassy in china")
d("### Document 33. Telegram 1196, Ambassador Caffery in Paris to the Secretary of State, March 13, 1945", "82.1", sum="33", cut=" Caffery 1196 to Stettinius, 13 March 1945",
  lead="The Ambassador in France (Caffery) to the Secretary of State. Telegram 1196. Paris, March 13, 1945, 7 p.m.; received March 14, 1:23 p.m.")
d("### Document 34. Memorandum, Stettinius to Roosevelt, March 16, 1945", "83.1", sum="34", cut=" Memorandum by Stettinius for Roosevelt, 16 March 1945",
  lead="Department of State, Washington. March 16, 1945. Secret. Memorandum for the President. Subject: Indo-China.")
d("#### Enclosure 1. Proposed statement", "84.1")
d("### Document 35. Memorandum, Admiral Leahy to the Secretary of State, March 17, 1945", "85.1", sum="35", cut=" Memorandum by Leahy to Hull, 17 March 1945",
  lead="The White House, Washington. March 17, 1945. Secret. Memorandum for the Secretary of State.")
d("### Document 36. Memorandum of conversation by Assistant Secretary Dunn, March 19, 1945", "86.1", sum="36", cut=" Memorandum of Conversation, Assistant Secretary Dunn, 19 March 1945",
  lead="Memorandum of conversation, by the Assistant Secretary of State (Dunn). Washington, March 19, 1945.")
d("### Document 37. Paraphrase of a message, Wedemeyer to Chennault, March 19, 1945", None, sum="37", cut=" Paraphrase of Wedemeyer to Chennault message, 19 March 1945")
d("#### Covering note, State-War-Navy Coordinating Committee, March 20, 1945", "87.1", lead="The State-War-Navy Coordinating Committee, Washington, D.C. March 20, 1945. Top secret. To Mr. Dunn.")
d("#### The message", "88.1", lead="Paraphrase, message to Chennault from Wedemeyer, 19 March 1945. Top secret.")
d("### Document 38. The Secretary of State to the French Ambassador (Bonnet), April 4, 1945", "89.1", sum="38", cut=" Stettinius to Bonnet, 4 April 1945",
  lead="The Secretary of State to the French Ambassador (Bonnet). Washington, April 4, 1945.")
# ------------------------------------------------------------------ foot notes: sources and page references go, what explains or adds stays
for k in "13.1 15.1 17.52 19.54 21.1 24.1 26.1 27.1 32.1 33.3 36.7 39.1 42.20 42.21 43.23 43.24 43.25 44.26 44.27 44.28 44.29 45.30 45.31 45.32 45.33 45.34 45.35 46.36 46.37 46.38 46.39 50.40 51.41 51.42 51.43 53.47 54.48 55.52 56.53 58.58 59.60 62.1 75.8 76.1 82.12 82.13".split(): B["notes"][k] = "drop"
for k in "17.51 23.1 34.4 38.8 42.22 75.9 86.16 86.17".split(): B["notes"][k] = "keep"
for k in "32.2 35.5 53.45".split(): B["notes"][k] = "lead"
B["notes"] |= {
 "52.44": "CBI: China, Burma, India.", "53.46": "Winant: American Ambassador in the United Kingdom.",
 "55.49": "SOE: Secret Operations Executive. OWI: Office of War Information. OSS: Office of Strategic Services.", "55.50": "-", "55.51": "-",
 "56.54": "Chauvel: Jean Chauvel, of the French Foreign Office. FFI: Forces Françaises de l'Intérieur. Lord Louis Mountbatten: Supreme Allied Commander, Southeast Asia Command.", "56.55": "-", "57.56": "-",
 "58.57": "Sextant: code word for the Cairo Conference of December, 1943.", "59.59": "Proposed reply not found in Department files."}
# ------------------------------------------------------------------ signatures and small things
B["signs"] = {"15": "Welles", "63": "E. S.", "64": {"handwritten: Henry L. Stimson": "Henry L. Stimson, Secretary of War", "Secretary of War.": "-"}, "77": "J. C. H. Bonbright",
 "79": {"handwritten: Patrick Hurley": "-", "Patrick J. Hurley": "Patrick J. Hurley"}, "87": {"handwritten: Cox": "R. E. Cox", "R.E.C.": "-"}, "49": "[Drafted by K. P. Landon; initialed by J. W. B.]"}
B["fixes"] = {
 "7": [["quoted in Document No. 11, page iv, following)", "quoted in Document 11.)"]],
 "15": [["293. News agencies", "News agencies"]],                              # the telegram's number stands in the heading and the opening line
 "35": [["frequemment", "fréquemment"], ["héreditaire.\"", "héréditaire.\" [In the English of Document 9A: \"For the Annamites, the Chinese, who have so frequently in the past invaded and ravaged their frontier regions, represent the hereditary enemy.\"]"]],
 "38": [["Please accept [etc.]", "Please accept, etc."]],
 "49": [["Indochina ____ country", "Indochina [blank] country"]],
 "56": [["316. ReEmbs 279, November 1, 4 [8] p.m.", "ReEmbs 279, November 1, 8 p.m."]],
 "57": [["V. sin[cerely,]", "Very sincerely,"]],
 "65": [["REDEPTEL [[?290]] ??? 4", "REDEPTEL 290 [garbled] 4"]],
 "67": [["[[?Motylev]]", "Motylev"]],
 "73": [["establishment ??? southern", "establishment [garbled] southern"]],
 "75": [["177. ReEmbs 116", "ReEmbs 116"], [" (1) Following is substance", "\n\n(1) Following is substance"]],
 "81": [["French Indochina./.", "French Indochina."]],
 "82": [["1196. General de Gaulle", "General de Gaulle"], ["could be sent.[\"]", "could be sent.\""]],
}
B["skip"] = [[35, "frequemment"], [35, "héreditaire"]]
B["everywhere"] = [[r"(?m)^THE PRESIDENT\b", "The President"], [r"(?m)^MARSHAL STALIN\b", "Marshal Stalin"],
                   [r"\bPRAVDA\b", "Pravda"], [r"\bTRUD\b", "Trud"]]   # newspapers typed in capitals
json.dump(B, open(sys.argv[1] if len(sys.argv) > 1 else "book.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
