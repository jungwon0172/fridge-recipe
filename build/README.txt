냉장고 파먹기 만드는 법

1. 글과 레시피는 build/content/ 에서 고칩니다. HTML을 직접 고치면 다음 생성 때 사라집니다.
   base.json + old1~3.txt = 처음 58개, new1~3.txt = 새 42개, more.txt = 변형과 곁들임
   ings.txt 재료 74종(별명, 분류, 열량), ingpages.txt 재료 페이지, combos.txt 조합, read.txt 읽을거리, tables.py 보관·상함·냉동·용어 표
2. 만들기: python3 build/build.py
3. 공유 이미지: node build/og.js (playwright와 build/fonts/BlackHanSans-Regular.ttf 필요. 구글 글꼴에서 받을 수 있음)
4. 점검: python3 build/check.py
5. 화면 모양과 기능은 build/static/ 에 있습니다. 고친 뒤 build.py의 VER 값을 바꿔야 방문자에게 바로 보입니다.

완성 사진 넣기: photos 폴더를 만들고 photos/레시피주소.jpg 로 저장한 뒤 2번을 실행합니다.
  예) 김치볶음밥(recipe/kimchi-fried-rice.html)은 photos/kimchi-fried-rice.jpg
  그림 대신 사진이 보이고 검색용 정보도 사진으로 바뀝니다. 권장 크기는 가로 1200 x 세로 900입니다.
