| ID | Input | Expected Output | Status | Note |
| --- | --- | --- | --- | --- |
| TR001 | a=-1, b=1, c=1 | isValid() -> false | Pass | a<0 |
| TR002 | a=0, b=1, c=1 | isValid() -> false | Pass | a=0 |
| TR003 | a=1, b=-1, c=1 | isValid() -> false | Pass | b<0 |
| TR004 | a=1, b=0, c=1 | isValid() -> false | Pass | b=0 |
| TR005 | a=1, b=1, c=-1 | isValid() -> false | Pass | c<0 |
| TR006 | a=1, b=1, c=0 | isValid() -> false | Pass | c=0 |
| TR007 | a=1, b=2, c=4 | isValid() -> false | Pass | a+b<c |
| TR008 | a=1, b=2, c=3 | isValid() -> false | Pass | a+b=c |
| TR009 | a=1, b=4, c=2 | isValid() -> false | Pass | a+c<b |
| TR010 | a=1, b=3, c=2 | isValid() -> false | Pass | a+c=b |
| TR011 | a=4, b=1, c=2 | isValid() -> false | Pass | b+c<a |
| TR012 | a=3, b=1, c=2 | isValid() -> false | Pass | b+c=a |
| TR013 | a=3, b=4, c=5 | isValid() -> True | Pass |  |
| TR014 | a=1, b=1, c=1 | isValid() -> true | Pass |  |
| TR015 | a=-3, b=-3, c=-3 | isEquilateral() -> false | Pass | invalid |
| TR016 | a=4, b=5, c=5 | isEquilateral() -> false | Pass | a!=b |
| TR017 | a=5, b=5, c=4 | isEquilateral() -> false | Pass | b!=c |
| TR018 | a=5, b=4, c=5 | isEquilateral() -> false | Pass |  |
| TR019 | a=5, b=5, c=5 | isEquilateral() -> true | Pass |  |
| TR020 | a=1, b=2, c=3 | isScalene() -> false | Pass | invalid |
| TR021 | a=5, b=5, c=4 | isScalene() -> false | Pass | a==b |
| TR022 | a=5, b=4, c=5 | isScalene() -> false | Pass | a==c |
| TR023 | a=4, b=5, c=5 | isScalene() -> false | Pass | b==c |
| TR024 | a=3, b=4, c=5 | isScalene() -> true | Pass |  |
| TR025 | a=2, b=3, c=4 | isScalene() -> true | Pass |  |
| TR026 | a=1, b=1, c=1 | isScalene() -> false | Pass |  |
