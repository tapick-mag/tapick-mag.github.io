# tapick.mag / 태픽

AI 소식과 직접 써 본 도구, 다시 쓰는 자료를 나누는 태픽의 정적 사이트 소스입니다. 공개 주소는 `https://tapick-mag.github.io/`이며 GitHub Pages가 main `/docs`를 배포합니다.

## 빌드

의존성은 Python 3 표준 라이브러리뿐입니다. 두 단계를 이 순서로 실행합니다.

```sh
python3 scripts/build-site.py      # 첫 공개본: /answer/, 브랜드 자료, 수령·안내 페이지
python3 v4/source/build_v4.py      # v4 디자인: 홈·글·분류·자료·챌린지 (docs/ 위에 덮어씀)
python3 -m http.server 63122 --bind 127.0.0.1 --directory docs
```

- `v4/inputs/content.json`: 글·분류·관련 자료. `state`는 `published` 또는 `draft`이며 draft는 출력하지 않습니다. 지금은 글이 없고 분류 다섯 개만 있습니다. 글이 0편이면 `/posts/`와 `/category/<key>/`는 "첫 글을 준비하고 있어요."를 보여 줍니다. `featured`는 선택이며 적으면 있는 글 주소 키여야 합니다. 글의 `kind: "skill"` 자료는 `source`에 적은 `v4/inputs/` 안의 SKILL.md를 씁니다.
- `v4/inputs/challenges.json`: 확정된 챌린지 하나와 옛 챌린지 주제. `challenge`(`eyebrow` 작은 표시, `title`, `summary` 한 줄, `button`, `when`, `needs` 준비물, `how`, `days` 정확히 3개, `keeps` 끝나면 남는 것)가 `/challenges/`에 그대로 나오고, `how`의 `@tapick.mag`은 인스타그램 링크가 됩니다. 일정은 `when`에 글로 적고, 접수 서버가 없으므로 `registration: "preparing"`만 허용하며 `cohorts`(기수·정원)는 비워 둡니다. 사이트는 아무것도 접수하지 않고, 알림 신청은 바깥 구글 폼 링크로만 받습니다. `waitlist_url`은 그 폼 주소이며 `https://docs.google.com/forms/`로 시작해야 하고 `/challenges/`의 '시작 전날 알림 받기' 단추가 새 탭으로 엽니다. `topics`의 `"listed": false`는 `/challenges/topics/<id>/`와 그림 페이지는 계속 만들되 `/challenges/`에서 링크하지 않습니다.
- `v4/inputs/presentation.json`: 홈의 만드는 사람 소개.
- `v4/inputs/resources.json`: 글에 딸리지 않은 그림 자료(`kind: "image"`). PNG 원본은 `v4/inputs/`에 두고 빌드가 `/downloads/<file>`로 바이트 그대로 복사하며, `/resources/<slug>/` 페이지를 만들고 `/resources/` 목록 맨 앞에 카드를 둡니다. 첫 항목은 홈의 자료 칸에도 나옵니다. 선택 필드 `guide`(`eyebrow`, `heading`, `facts`: [이름, 값] 목록, `steps`, `prompts`, `note`)를 적으면 상세 페이지의 그림·받기 단추 아래에 같은 내용을 글로 두고 `prompts`는 줄마다 복사 단추를 붙입니다. `prompts`는 선택이며, 없으면 '이렇게 시켜 보세요' 제목과 복사 칸이 나오지 않습니다. `guide`가 없으면 페이지는 그대로입니다. 선택 필드 `action`(`label` 단추 글, `note` 단추 안 작은 글, `url` https 주소, 세 칸 모두 필수)을 적으면 소개 바로 아래에 바깥 글을 새 창으로 여는 단추를 둡니다. `action` 안의 선택 필드 `hint`는 단추 바로 아래 안내 한 문단입니다. 선택 필드 `copy`(`heading`, `text`, `button`, `template_heading`, `template`, `note`, 여섯 칸 모두 필수)를 적으면 소개 바로 아래, 그림 위에 `text`를 복사하는 칸과 한 줄 틀, 주의를 둡니다. `copy` 안의 선택 필드 `hint`는 복사 단추 바로 아래 안내 한 줄(복사되는 글에는 들어가지 않음)이고, `template_hint`는 한 줄 틀 바로 아래 설명 한 문단이며, `examples`([이름, 글] 목록)는 한 줄 틀 아래 예시입니다. 선택 필드 `title_lines`(글 목록)는 상세 페이지 제목을 좁은 화면에서 나눌 자리이며, 빈칸으로 이으면 `title`과 같아야 합니다. `fact`와 `link`(맨 아래 출처 줄)도 선택이며, 둘 다 적거나 둘 다 뺍니다.
- v4 공용 파일은 `site.css`, `site.js`, `data.js`입니다. 첫 공개본의 `style.css`, `app.js`는 남아 있는 `privacy/`, `receive/`, `resources/brand-assets/`, `404.html`이 계속 사용합니다.
- 로고·심볼·Pretendard는 `brand/`, `answer/assets/` 원본을 바이트 그대로 복사합니다.
- v4 빌드는 첫 공개본의 `/challenges/guide/`를 v4 챌린지 주제로 대체해 지우고 `sitemap.xml`을 새로 씁니다. 생성 목록은 `v4/generated.json`이며, 다시 빌드할 때 이전 목록에만 있던 파일과 그래서 비게 된 폴더를 지웁니다.

## 경로

`/`(=`/home/`), `/posts/`, `/posts/<slug>/`, `/category/<key>/`, `/resources/`, `/resources/<slug>/`, `/resources/brand-assets/`, `/challenges/`, `/challenges/topics/<id>/`, `/images/<name>/`, `/answer/`.

기존 독립 서비스 `/answer/`와 브랜드 자료 다운로드 파일은 원본 그대로 보존합니다. 사이트에 회원가입·방문 추적·신청 접수 기능은 없습니다. 챌린지 알림 신청은 바깥 구글 폼으로만 받고, 받는 정보와 지우는 시점은 `/privacy/#challenge-waitlist`에 적습니다.
