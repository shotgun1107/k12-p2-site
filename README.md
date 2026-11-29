# P2 Site

K12 P2의 한국어 정적 소개 사이트입니다. 홈(/), 소개(/about), 이용 안내(/guide)를 제공합니다.

로컬에서 실행하려면 저장소 루트에서 다음 명령을 실행하고 브라우저에서 http://localhost:8080/을 엽니다.

    python3 -B server.py

K12 로컬 검사는 저장소 루트에서 실행합니다.

    ~/.local/bin/k12ctl --repo "$PWD" --check-config "$PWD/k12/check.json" check

GET /healthz는 준비 상태를 JSON으로 반환합니다. GET /version은 K12_COMMIT에 주입된 전체 커밋 SHA를 version 필드로 반환합니다. 로컬 실행에서 K12_COMMIT을 생략하면 version은 dev입니다.
