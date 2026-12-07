from _mfl import mfl
SUBJECT = 'AQA_ALEVEL_GERM_7662'; STEM = 'AQA_7662'
SOURCE_NOTE = 'AQA A-level German 7662 themes and works; questions tagged by keyword rules and a text model'
SECTIONS = mfl(None, [
 ('S1', 'Family in a changing society', r'familie|ehe|eltern|kinder|partnerschaft|scheidung|großeltern|beziehung'),
 ('S2', 'The digital world', r'internet|digital|soziale netzwerke|online|handy|technologie|smartphone|app\b|bildschirm|computer'),
 ('S3', 'Youth culture: fashion, music, television', r'jugend|mode|musik|fernsehen|trend|idol|stil'),
 ('S4', 'Festivals, traditions, art and architecture', r'fest|tradition|brauch|kunst|architektur|bauhaus|museum|karneval|weihnacht'),
 ('S5', 'Cultural life in Berlin', r'berlin|kultur|theater|club|mauer'),
 ('S6', 'Immigration, integration and racism', r'einwander|migra|immigr|integration|flüchtling|asyl|rassismus|ausländer|multikulti|vorurteil|diskriminier'),
 ('C1', 'Germany and the EU', r'europäische union|\beu\b|europa'),
 ('C2', 'Politics and youth', r'politik|wahl|wählen|jugendliche|partei|demonstr|engagement'),
 ('C3', 'German reunification and its consequences', r'wiedervereinigung|ddr|wende|osten|westen|mauerfall|stasi|einheit')],
 [r'roman|drama|novelle|autor|figur|erzähl|der besuch der alten dame|der vorleser|die verwandlung|der kontrabass|andorra|der zerbrochne krug|emil|die physiker|schlink|kafka|dürrenmatt|frisch|brecht|mutter courage|draußen vor der tür',
  r'film|regisseur|szene|kamera|good bye,? lenin|das leben der anderen|lola rennt|sophie scholl|die welle|almanya|der untergang|becker|tykwer'],
 r'übersetz|translate|ins englische|ins deutsche')
