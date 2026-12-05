# exercises.py - 기초 문제집 데이터
# 이 파일은 "딕셔너리의 리스트"입니다. BASIC_PROBLEMS 안의 딕셔너리 하나가 문제 하나입니다.
# 각 문제는 id, topic, title, description, starter_code, expected_output, hint, solution, explanation 키를 가집니다.

# 주제 목록 (문제는 이 순서대로 묶여 있습니다)
TOPICS = ["변수와 자료형", "입력 받기", "조건문", "반복문", "리스트", "함수"]

BASIC_PROBLEMS = [
    # ---------------- 변수와 자료형 ----------------
    {
        "id": "var-1",
        "topic": "변수와 자료형",
        "title": "첫 인사 출력하기",
        "description": """화면에 인사말을 출력해 봅시다. print() 안에 글자를 따옴표로 감싸서 넣으면 화면에 보여 줍니다.
아래와 똑같이 출력해 주세요.

```
안녕하세요, 파이썬!
```""",
        "starter_code": """# print()를 사용해서 인사말을 출력해 보세요.
# 여기에 코드를 작성하세요
""",
        "expected_output": "안녕하세요, 파이썬!\n",
        "hint": "print(\"글자\") 처럼 따옴표 안에 출력할 글자를 넣으세요. 쉼표와 느낌표도 똑같이 써야 해요.",
        "solution": """print("안녕하세요, 파이썬!")
""",
        "explanation": "print()는 괄호 안의 내용을 화면에 출력하는 함수예요. 글자(문자열)는 따옴표로 감싸야 합니다.",
    },
    {
        "id": "var-2",
        "topic": "변수와 자료형",
        "title": "변수로 자기소개하기",
        "description": """변수 name과 age가 이미 만들어져 있어요. f-문자열(f"...")을 사용해서 변수 값을 문장 속에 넣어 출력해 주세요.
아래와 똑같이 출력해야 합니다.

```
저는 민수이고, 15살입니다.
```""",
        "starter_code": """name = "민수"
age = 15

# f-문자열을 사용해서 문장을 출력해 보세요.
# 여기에 코드를 작성하세요
""",
        "expected_output": "저는 민수이고, 15살입니다.\n",
        "hint": "따옴표 앞에 f를 붙이고, 변수는 중괄호 {} 로 감싸요. 예: f\"{name}님\"",
        "solution": """name = "민수"
age = 15

print(f"저는 {name}이고, {age}살입니다.")
""",
        "explanation": "f-문자열은 {} 안에 변수를 넣어 문장 속에 값을 끼워 넣는 편리한 방법이에요.",
    },
    {
        "id": "var-3",
        "topic": "변수와 자료형",
        "title": "총 가격 계산하기",
        "description": """사탕 한 개의 가격(price)과 개수(count)가 변수로 주어져 있어요. 두 값을 곱해서 total 변수에 저장하고, 결과를 출력해 주세요.
아래와 똑같은 형식으로 출력해야 합니다.

```
총 가격: 3600원
```""",
        "starter_code": """price = 1200   # 사탕 한 개의 가격
count = 3      # 사탕 개수

# price와 count를 곱해서 total에 저장하세요.
# 여기에 코드를 작성하세요

# total을 사용해서 결과를 출력하세요.
""",
        "expected_output": "총 가격: 3600원\n",
        "hint": "곱셈은 * 기호를 써요. total = price * count 로 계산한 뒤 f\"총 가격: {total}원\" 으로 출력하세요.",
        "solution": """price = 1200
count = 3

total = price * count

print(f"총 가격: {total}원")
""",
        "explanation": "변수에 계산 결과를 저장해 두면 나중에 다시 쓰기 쉬워요. 숫자(int)는 +, -, *, / 로 계산할 수 있습니다.",
    },
    {
        "id": "var-4",
        "topic": "변수와 자료형",
        "title": "문자열 숫자 더하기",
        "description": """a와 b에는 숫자처럼 보이지만 사실은 글자(문자열)인 값이 들어 있어요. int()로 정수로 바꾸어 더한 합계를 출력하고, 그 합계를 2로 나눈 평균도 출력해 주세요.
평균은 나눗셈(/)을 쓰면 소수(float)로 나옵니다. 아래와 똑같이 두 줄로 출력해야 합니다.

```
합계: 30
평균: 15.0
```""",
        "starter_code": """a = "10"
b = "20"

# int()로 숫자로 바꿔서 합계를 구하세요.
# 여기에 코드를 작성하세요

# 합계와 평균을 두 줄로 출력하세요.
""",
        "expected_output": "합계: 30\n평균: 15.0\n",
        "hint": "total = int(a) + int(b) 로 합계를 구하고, 평균은 total / 2 로 구해요. / 는 항상 소수로 나온다는 점을 기억하세요.",
        "solution": """a = "10"
b = "20"

total = int(a) + int(b)
average = total / 2

print(f"합계: {total}")
print(f"평균: {average}")
""",
        "explanation": "int()로 문자열을 정수로 바꿀 수 있어요. 그리고 / 나눗셈의 결과는 항상 소수(float)입니다.",
    },

    # ---------------- 입력 받기 ----------------
    {
        "id": "input-1",
        "topic": "입력 받기",
        "title": "이름 입력받아 인사하기",
        "description": """`input()`으로 이름을 입력받아 인사해 주세요. 입력값 칸에 `철수`가 들어 있어요.
`input("이름: ")`처럼 안내 문구를 써도 괜찮아요. 채점할 때는 안내 문구를 빼고 print 출력만 비교해요.
아래와 똑같이 출력해야 합니다.

```
안녕하세요, 철수님!
```""",
        "starter_code": """# input()으로 이름을 입력받아 name에 저장하고 인사를 출력하세요.
# 여기에 코드를 작성하세요
""",
        "expected_output": "안녕하세요, 철수님!\n",
        "hint": "name = input() 으로 값을 받고, print(f\"안녕하세요, {name}님!\") 으로 출력하세요.",
        "solution": """name = input("이름: ")

print(f"안녕하세요, {name}님!")
""",
        "explanation": "input()은 사용자가 입력한 값을 글자(문자열)로 돌려줘요. 그 값을 변수에 저장해 두면 f-문자열로 문장에 넣을 수 있습니다.",
        "stdin": "철수\n",
    },
    {
        "id": "input-2",
        "topic": "입력 받기",
        "title": "두 수 입력받아 더하기",
        "description": """숫자 두 개를 입력받아 합계를 출력해 주세요. 입력값 칸에 두 줄이 들어 있어요. 첫 번째 줄은 `3`, 두 번째 줄은 `4`입니다.
`input()`은 숫자를 입력해도 항상 글자(문자열)로 돌려줘요. `int()`로 정수로 바꿔서 더해야 합니다.
아래와 똑같이 출력해야 합니다.

```
합계: 7
```""",
        "starter_code": """a = input()
b = input()

# a와 b를 정수로 바꿔서 더한 뒤 출력하세요.
# 여기에 코드를 작성하세요
""",
        "expected_output": "합계: 7\n",
        "hint": "그냥 a + b 를 하면 \"3\" + \"4\" = \"34\" 가 돼요. int(a) + int(b) 처럼 정수로 바꾼 뒤 더하세요.",
        "solution": """a = input()
b = input()

total = int(a) + int(b)

print(f"합계: {total}")
""",
        "explanation": "input()의 결과는 항상 문자열이라서 \"3\" + \"4\"는 \"34\"가 돼요. int()로 바꾸면 3 + 4 = 7로 계산됩니다.",
        "stdin": "3\n4\n",
    },
    {
        "id": "input-3",
        "topic": "입력 받기",
        "title": "10년 후 나이 계산하기",
        "description": """나이를 입력받아 현재 나이와 10년 후의 나이를 출력해 주세요. 입력값 칸에 `15`가 들어 있어요.
입력값은 글자이므로 `int()`로 바꿔야 계산할 수 있어요. 아래와 똑같이 두 줄로 출력해야 합니다.

```
올해 나이: 15살
10년 후: 25살
```""",
        "starter_code": """# 나이를 입력받아 int()로 바꾼 뒤 두 줄을 출력하세요.
# 여기에 코드를 작성하세요
""",
        "expected_output": "올해 나이: 15살\n10년 후: 25살\n",
        "hint": "age = int(input()) 로 받으면 바로 숫자로 쓸 수 있어요. 10년 후는 age + 10 이에요.",
        "solution": """age = int(input("나이: "))

print(f"올해 나이: {age}살")
print(f"10년 후: {age + 10}살")
""",
        "explanation": "int(input())처럼 겹쳐 쓰면 입력과 숫자 변환을 한 번에 할 수 있어요. f-문자열의 {} 안에서는 age + 10 같은 계산도 가능합니다.",
        "stdin": "15\n",
    },
    {
        "id": "input-4",
        "topic": "입력 받기",
        "title": "간단한 영수증 만들기",
        "description": """상품 이름과 개수, 그리고 가격을 입력받아 영수증을 출력해 주세요. 입력값 칸에 세 줄이 들어 있어요.
첫 번째 줄은 `사과`, 두 번째 줄은 `3`(개수), 세 번째 줄은 `1.5`(한 개 가격, 소수)예요.
개수는 `int()`, 가격은 `float()`로 바꿔 주세요. 아래와 똑같이 출력해야 합니다.

```
사과 3개
합계: 4.5
```""",
        "starter_code": """# 이름, 개수, 가격 순서로 입력받아 영수증을 출력하세요.
# 여기에 코드를 작성하세요
""",
        "expected_output": "사과 3개\n합계: 4.5\n",
        "hint": "개수는 int(input()), 가격은 float(input()) 으로 받아요. 합계는 count * price 입니다.",
        "solution": """item = input("상품: ")
count = int(input("개수: "))
price = float(input("가격: "))

print(f"{item} {count}개")
print(f"합계: {count * price}")
""",
        "explanation": "소수가 들어올 수 있는 값은 float()로 바꿔요. 정수(int)와 소수(float)를 곱하면 결과는 소수가 됩니다.",
        "stdin": "사과\n3\n1.5\n",
    },

    # ---------------- 조건문 ----------------
    {
        "id": "if-1",
        "topic": "조건문",
        "title": "합격인지 확인하기",
        "description": """점수(score)가 60점 이상이면 "합격입니다"를, 그렇지 않으면 "불합격입니다"를 출력하는 코드를 완성해 주세요.
지금 score는 85점이므로 아래처럼 출력되어야 합니다.

```
합격입니다
```""",
        "starter_code": """score = 85

# if / else 를 사용해서 합격 여부를 출력하세요.
# 여기에 코드를 작성하세요
""",
        "expected_output": "합격입니다\n",
        "hint": "if score >= 60: 다음 줄에 들여쓰기를 하고 print를 쓰세요. 그 아래에 else: 도 같은 방식으로 써요.",
        "solution": """score = 85

if score >= 60:
    print("합격입니다")
else:
    print("불합격입니다")
""",
        "explanation": "if 문은 조건이 참일 때만 들여쓴 코드를 실행하고, else는 조건이 거짓일 때 실행됩니다.",
    },
    {
        "id": "if-2",
        "topic": "조건문",
        "title": "홀수 짝수 구분하기",
        "description": """숫자 number가 짝수인지 홀수인지 알려 주는 코드를 완성해 주세요. 2로 나눈 나머지를 구하는 % 연산자를 사용하면 돼요.
지금 number는 7이므로 아래처럼 출력되어야 합니다.

```
7은(는) 홀수입니다
```
짝수라면 "짝수입니다"라고 출력해야 해요.""",
        "starter_code": """number = 7

# number % 2 의 결과로 짝수/홀수를 구분해 출력하세요.
# 여기에 코드를 작성하세요
""",
        "expected_output": "7은(는) 홀수입니다\n",
        "hint": "number % 2 == 0 이면 짝수예요. 같은지 비교할 때는 = 가 아니라 == 를 씁니다.",
        "solution": """number = 7

if number % 2 == 0:
    print(f"{number}은(는) 짝수입니다")
else:
    print(f"{number}은(는) 홀수입니다")
""",
        "explanation": "% 는 나머지를 구하는 연산자이고, == 는 두 값이 같은지 비교하는 연산자예요.",
    },
    {
        "id": "if-3",
        "topic": "조건문",
        "title": "성적 등급 매기기",
        "description": """점수에 따라 등급을 출력해 주세요. 90점 이상은 "A", 80점 이상은 "B", 70점 이상은 "C", 그 아래는 "D"입니다.
지금 score는 83점이므로 아래처럼 출력되어야 합니다.

```
등급: B
```""",
        "starter_code": """score = 83

# if / elif / else 를 사용해서 등급을 출력하세요.
# 여기에 코드를 작성하세요
""",
        "expected_output": "등급: B\n",
        "hint": "높은 점수부터 차례로 검사하세요. if score >= 90: ... elif score >= 80: ... 처럼 이어서 쓰면 됩니다.",
        "solution": """score = 83

if score >= 90:
    print("등급: A")
elif score >= 80:
    print("등급: B")
elif score >= 70:
    print("등급: C")
else:
    print("등급: D")
""",
        "explanation": "elif를 쓰면 여러 조건을 위에서부터 차례로 검사할 수 있고, 처음으로 참인 곳 하나만 실행돼요.",
    },
    {
        "id": "if-4",
        "topic": "조건문",
        "title": "놀이공원 입장 확인",
        "description": """놀이공원은 나이(age)가 10살 이상이면서 표(has_ticket)를 가지고 있어야 입장할 수 있어요. 두 조건을 and로 연결해서 확인해 주세요.
지금 age는 12, has_ticket은 True이므로 아래처럼 출력되어야 합니다.

```
입장 가능합니다
```
조건을 만족하지 못하면 "입장할 수 없습니다"를 출력해야 해요.""",
        "starter_code": """age = 12
has_ticket = True

# and 를 사용해서 두 조건을 모두 확인하세요.
# 여기에 코드를 작성하세요
""",
        "expected_output": "입장 가능합니다\n",
        "hint": "if age >= 10 and has_ticket: 처럼 쓸 수 있어요. has_ticket은 이미 True/False 값이라 따로 비교하지 않아도 됩니다.",
        "solution": """age = 12
has_ticket = True

if age >= 10 and has_ticket:
    print("입장 가능합니다")
else:
    print("입장할 수 없습니다")
""",
        "explanation": "and는 두 조건이 모두 참일 때만 참이에요. or는 둘 중 하나만 참이어도 참입니다.",
    },

    # ---------------- 반복문 ----------------
    {
        "id": "loop-1",
        "topic": "반복문",
        "title": "1부터 5까지 출력하기",
        "description": """for 문과 range()를 사용해서 1부터 5까지의 숫자를 한 줄에 하나씩 출력해 주세요.
아래와 똑같이 출력해야 합니다.

```
1
2
3
4
5
```""",
        "starter_code": """# for 문과 range()를 사용해서 1부터 5까지 출력하세요.
# 여기에 코드를 작성하세요
""",
        "expected_output": "1\n2\n3\n4\n5\n",
        "hint": "range(1, 6)은 1, 2, 3, 4, 5를 만들어요. 끝 숫자는 포함되지 않는다는 점을 기억하세요.",
        "solution": """for i in range(1, 6):
    print(i)
""",
        "explanation": "range(시작, 끝)은 시작부터 '끝 직전'까지의 숫자를 만들어 주고, for 문은 그 숫자를 하나씩 꺼내 반복해요.",
    },
    {
        "id": "loop-2",
        "topic": "반복문",
        "title": "1부터 10까지 더하기",
        "description": """1부터 10까지의 모든 숫자를 더한 합계를 구해서 출력해 주세요. total 변수를 0으로 시작해서 반복할 때마다 숫자를 더해 나가면 됩니다.
아래와 똑같은 형식으로 출력해야 합니다.

```
1부터 10까지의 합: 55
```""",
        "starter_code": """total = 0

# for 문으로 1부터 10까지 total에 더해 가세요.
# 여기에 코드를 작성하세요

# 반복이 끝난 뒤에 합계를 출력하세요.
""",
        "expected_output": "1부터 10까지의 합: 55\n",
        "hint": "반복문 안에서 total = total + i (또는 total += i) 를 하세요. print는 반복문 바깥(들여쓰기 없이)에 써야 한 번만 출력돼요.",
        "solution": """total = 0

for i in range(1, 11):
    total += i

print(f"1부터 10까지의 합: {total}")
""",
        "explanation": "변수를 0으로 두고 반복하면서 계속 더하는 방법을 '누적'이라고 해요. 합계를 구할 때 자주 쓰입니다.",
    },
    {
        "id": "loop-3",
        "topic": "반복문",
        "title": "카운트다운 만들기",
        "description": """while 문을 사용해서 3부터 1까지 거꾸로 세고, 마지막에 "출발!"을 출력해 주세요.
아래와 똑같이 출력해야 합니다.

```
3
2
1
출발!
```""",
        "starter_code": """count = 3

# while 문으로 count가 1 이상인 동안 반복하세요.
# 여기에 코드를 작성하세요

# 반복이 끝나면 "출발!"을 출력하세요.
""",
        "expected_output": "3\n2\n1\n출발!\n",
        "hint": "while count >= 1: 안에서 count를 출력하고 count -= 1 로 하나씩 줄여야 해요. 줄이지 않으면 끝나지 않는 반복이 됩니다!",
        "solution": """count = 3

while count >= 1:
    print(count)
    count -= 1

print("출발!")
""",
        "explanation": "while 문은 조건이 참인 동안 계속 반복해요. 반복 안에서 조건이 언젠가 거짓이 되도록 값을 바꿔 주는 것이 중요합니다.",
    },
    {
        "id": "loop-4",
        "topic": "반복문",
        "title": "별 삼각형 그리기",
        "description": """반복문 안에 반복문을 넣어서 별(*) 삼각형을 그려 보세요. 첫 줄에는 별 1개, 둘째 줄에는 2개, 셋째 줄에는 3개를 출력합니다.
아래와 똑같이 출력해야 합니다.

```
*
**
***
```
힌트: print("*", end="")는 줄을 바꾸지 않고 출력하고, print()만 쓰면 줄이 바뀝니다.""",
        "starter_code": """for i in range(1, 4):
    # 안쪽 반복문으로 별을 i개 출력하세요. (줄을 바꾸지 않도록 end="" 사용)
    # 여기에 코드를 작성하세요

    # 한 줄이 끝나면 줄을 바꾸세요.
""",
        "expected_output": "*\n**\n***\n",
        "hint": "안쪽에 for j in range(i): print(\"*\", end=\"\") 를 쓰고, 그 바깥(바깥 반복문 안)에 print() 를 한 번 써서 줄을 바꾸세요.",
        "solution": """for i in range(1, 4):
    for j in range(i):
        print("*", end="")
    print()
""",
        "explanation": "반복문 안에 또 반복문을 넣을 수 있어요(중첩 반복문). 바깥 반복이 한 번 돌 때 안쪽 반복은 처음부터 끝까지 돕니다.",
    },

    # ---------------- 리스트 ----------------
    {
        "id": "list-1",
        "topic": "리스트",
        "title": "리스트에서 꺼내기",
        "description": """과일 리스트 fruits에서 첫 번째 과일과 마지막 과일을 꺼내 출력해 주세요. 리스트의 번호(인덱스)는 0부터 시작하고, -1은 맨 마지막을 뜻합니다.
아래와 똑같이 두 줄로 출력해야 합니다.

```
사과
포도
```""",
        "starter_code": """fruits = ["사과", "바나나", "딸기", "포도"]

# 첫 번째와 마지막 과일을 각각 한 줄씩 출력하세요.
# 여기에 코드를 작성하세요
""",
        "expected_output": "사과\n포도\n",
        "hint": "fruits[0]이 첫 번째, fruits[-1]이 마지막이에요. 각각 print()로 출력하세요.",
        "solution": """fruits = ["사과", "바나나", "딸기", "포도"]

print(fruits[0])
print(fruits[-1])
""",
        "explanation": "리스트는 여러 값을 순서대로 담는 상자예요. 번호는 0부터 시작하고, 음수 번호는 뒤에서부터 셉니다.",
    },
    {
        "id": "list-2",
        "topic": "리스트",
        "title": "리스트에 값 추가하기",
        "description": """numbers 리스트 끝에 4를 추가(append)한 뒤, 리스트 전체와 길이(len)를 출력해 주세요.
아래와 똑같이 두 줄로 출력해야 합니다.

```
[1, 2, 3, 4]
길이: 4
```""",
        "starter_code": """numbers = [1, 2, 3]

# numbers 끝에 4를 추가하세요.
# 여기에 코드를 작성하세요

# 리스트와 길이를 출력하세요.
""",
        "expected_output": "[1, 2, 3, 4]\n길이: 4\n",
        "hint": "numbers.append(4) 로 추가하고, print(numbers) 로 리스트를, print(f\"길이: {len(numbers)}\") 로 길이를 출력하세요.",
        "solution": """numbers = [1, 2, 3]

numbers.append(4)

print(numbers)
print(f"길이: {len(numbers)}")
""",
        "explanation": "append()는 리스트 맨 뒤에 값을 추가하고, len()은 리스트에 들어 있는 값의 개수를 알려 줘요.",
    },
    {
        "id": "list-3",
        "topic": "리스트",
        "title": "친구들에게 인사하기",
        "description": """names 리스트에 있는 친구 이름을 하나씩 꺼내서 인사말을 출력해 주세요. for 문으로 리스트를 직접 반복할 수 있어요.
아래와 똑같이 출력해야 합니다.

```
안녕, 민수!
안녕, 지영!
안녕, 철수!
```""",
        "starter_code": """names = ["민수", "지영", "철수"]

# for 문으로 names의 이름을 하나씩 꺼내 인사하세요.
# 여기에 코드를 작성하세요
""",
        "expected_output": "안녕, 민수!\n안녕, 지영!\n안녕, 철수!\n",
        "hint": "for name in names: 라고 쓰면 name에 이름이 하나씩 들어와요. 그 안에서 f\"안녕, {name}!\" 을 출력하세요.",
        "solution": """names = ["민수", "지영", "철수"]

for name in names:
    print(f"안녕, {name}!")
""",
        "explanation": "for 변수 in 리스트: 형태로 리스트의 값을 처음부터 끝까지 하나씩 꺼내 쓸 수 있어요.",
    },
    {
        "id": "list-4",
        "topic": "리스트",
        "title": "점수 통계 구하기",
        "description": """scores 리스트의 합계, 최고 점수, 최저 점수, 평균을 구해서 출력해 주세요. sum(), max(), min(), len()을 사용하면 쉬워요.
아래와 똑같이 네 줄로 출력해야 합니다.

```
합계: 400
최고 점수: 95
최저 점수: 60
평균: 80.0
```""",
        "starter_code": """scores = [70, 85, 90, 60, 95]

# sum(), max(), min() 으로 값을 구하고 평균도 계산하세요.
# 여기에 코드를 작성하세요

# 네 줄로 출력하세요.
""",
        "expected_output": "합계: 400\n최고 점수: 95\n최저 점수: 60\n평균: 80.0\n",
        "hint": "total = sum(scores), average = total / len(scores) 처럼 구해요. max(scores)와 min(scores)도 써 보세요.",
        "solution": """scores = [70, 85, 90, 60, 95]

total = sum(scores)
highest = max(scores)
lowest = min(scores)
average = total / len(scores)

print(f"합계: {total}")
print(f"최고 점수: {highest}")
print(f"최저 점수: {lowest}")
print(f"평균: {average}")
""",
        "explanation": "sum, max, min, len 같은 내장 함수를 쓰면 리스트의 통계를 반복문 없이 간단히 구할 수 있어요.",
    },

    # ---------------- 함수 ----------------
    {
        "id": "func-1",
        "topic": "함수",
        "title": "인사 함수 만들기",
        "description": """이름을 받아서 인사말을 출력하는 함수 greet(name)을 만들고, "철수"를 넣어 호출해 주세요.
아래와 똑같이 출력해야 합니다.

```
안녕하세요, 철수님!
```""",
        "starter_code": """# greet 함수를 완성하세요.
def greet(name):
    # 여기에 코드를 작성하세요
    pass

# 함수를 호출하세요. (아래에 greet("철수")를 호출하는 코드를 작성하세요)
""",
        "expected_output": "안녕하세요, 철수님!\n",
        "hint": "함수 안에서 print(f\"안녕하세요, {name}님!\")을 쓰고, 함수 바깥에서 greet(\"철수\")로 호출하세요. pass는 지워도 돼요.",
        "solution": """def greet(name):
    print(f"안녕하세요, {name}님!")

greet("철수")
""",
        "explanation": "def로 함수를 만들면 같은 코드를 이름만 불러서 다시 쓸 수 있어요. 괄호 안의 name을 매개변수라고 합니다.",
    },
    {
        "id": "func-2",
        "topic": "함수",
        "title": "더하기 함수와 return",
        "description": """두 수를 받아서 합을 돌려주는(return) 함수 add(a, b)를 만들어 주세요. 그리고 add(3, 5)의 결과를 아래처럼 출력해 주세요.

```
3 + 5 = 8
```""",
        "starter_code": """# add 함수를 완성하세요. (계산 결과를 return 해야 해요)
def add(a, b):
    # 여기에 코드를 작성하세요
    pass

# add(3, 5)의 결과를 result에 저장하고 출력하세요.
""",
        "expected_output": "3 + 5 = 8\n",
        "hint": "함수 안에서 return a + b 를 쓰세요. 호출한 쪽에서는 result = add(3, 5) 로 값을 받고 f\"3 + 5 = {result}\" 로 출력해요.",
        "solution": """def add(a, b):
    return a + b

result = add(3, 5)
print(f"3 + 5 = {result}")
""",
        "explanation": "return은 함수가 계산한 값을 호출한 곳으로 돌려줘요. 돌려받은 값은 변수에 저장해서 쓸 수 있습니다.",
    },
    {
        "id": "func-3",
        "topic": "함수",
        "title": "기본값이 있는 거듭제곱",
        "description": """base를 exp번 곱한 값을 돌려주는 함수 power(base, exp=2)를 만들어 주세요. exp를 생략하면 제곱(2)으로 계산합니다. 거듭제곱은 ** 연산자를 쓰면 돼요.
power(5)와 power(2, 3)의 결과를 아래처럼 출력해 주세요.

```
25
8
```""",
        "starter_code": """# exp의 기본값이 2인 power 함수를 완성하세요.
def power(base, exp=2):
    # 여기에 코드를 작성하세요
    pass

# power(5)와 power(2, 3)의 결과를 각각 출력하세요.
""",
        "expected_output": "25\n8\n",
        "hint": "함수 안에서 return base ** exp 를 쓰세요. 호출은 print(power(5)), print(power(2, 3)) 입니다.",
        "solution": """def power(base, exp=2):
    return base ** exp

print(power(5))
print(power(2, 3))
""",
        "explanation": "매개변수에 기본값(exp=2)을 주면 그 값을 생략하고 호출해도 돼요. 값을 직접 넘기면 기본값 대신 그 값을 씁니다.",
    },
    {
        "id": "func-4",
        "topic": "함수",
        "title": "반복문에서 함수 호출하기",
        "description": """숫자가 짝수이면 True, 홀수이면 False를 돌려주는 함수 is_even(n)을 만들어 주세요. 그리고 1부터 5까지 반복하면서 함수를 호출해 결과를 출력합니다.
아래와 똑같이 출력해야 합니다.

```
1: 홀수
2: 짝수
3: 홀수
4: 짝수
5: 홀수
```""",
        "starter_code": """# 짝수면 True, 홀수면 False를 돌려주는 함수를 완성하세요.
def is_even(n):
    # 여기에 코드를 작성하세요
    pass

# 1부터 5까지 반복하면서 is_even을 호출하고 결과를 출력하세요.
""",
        "expected_output": "1: 홀수\n2: 짝수\n3: 홀수\n4: 짝수\n5: 홀수\n",
        "hint": "함수는 return n % 2 == 0 으로 만들 수 있어요. 반복문 안에서 if is_even(i): 로 나누어 출력하세요.",
        "solution": """def is_even(n):
    return n % 2 == 0

for i in range(1, 6):
    if is_even(i):
        print(f"{i}: 짝수")
    else:
        print(f"{i}: 홀수")
""",
        "explanation": "함수는 반복문 안에서 여러 번 호출할 수 있어요. 한 번 만들어 두면 계속 재사용할 수 있다는 것이 함수의 장점입니다.",
    },
]
