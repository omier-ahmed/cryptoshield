"""Small built-in vocabularies used by the synthetic data generators and by
feature extraction. Written for this project; no external datasets needed."""

COMMON_PASSWORDS = """
123456 password 123456789 12345678 12345 qwerty 1234567 111111 123123 abc123
password1 1234 iloveyou 000000 qwerty123 dragon monkey letmein football baseball
sunshine princess welcome shadow superman michael master hello freedom whatever
trustno1 batman login admin admin123 passw0rd starwars cheese computer jordan
pokemon soccer hockey killer charlie ashley nicole jessica pepper zxcvbn asdfgh
qazwsx 654321 987654321 666666 121212 7777777 secret summer winter spring
flower hunter ranger buster thomas tigger robert daniel matrix mustang access
internet samsung google apple lovely hottie love angel bailey family
""".split()

WORDS = """
apple river stone cloud tiger eagle forest ocean silver golden planet rocket
coffee pizza mango lemon orange banana purple yellow summer winter castle dragon
falcon garden harbor island jungle kitten ladder marble needle oyster pepper
quartz rabbit saddle tunnel umbrella velvet walnut zebra anchor breeze candle
desert ember feather glacier hammer igloo jasmine kettle lantern meadow nectar
orchid pebble quiver raven shadow thunder violet willow canyon copper crystal
dolphin engine fabric galaxy helmet ivory jacket koala lagoon mirror nutmeg
olive parrot puzzle radar salmon tablet unicorn vapor wizard yogurt bridge
cairo nile pharaoh desert pyramid sphinx delta luxor aswan giza alex
""".split()

NAMES = """
ahmed mohamed omar ali sara mona nour youssef mariam hana karim adam laila
john mike david sarah emma olivia james lucas sophia mia noah liam anna
""".split()

KEYBOARD_ROWS = ["qwertyuiop", "asdfghjkl", "zxcvbnm", "1234567890"]

LEET = str.maketrans({"a": "@", "e": "3", "i": "1", "o": "0", "s": "$", "t": "7"})
UNLEET = str.maketrans({"@": "a", "4": "a", "3": "e", "1": "i", "!": "i", "0": "o", "$": "s", "5": "s", "7": "t"})
