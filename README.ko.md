# Sysruna / fromfive

5분 리듬으로 동작하는 무토큰(0-Token) 스케줄 감시 데몬 및 비용·오류 서킷 브레이커 런타임입니다.

[English README](./README.md) · [`llms.txt`](./llms.txt) · [`llms-full.txt`](./llms-full.txt) · [서비스 매니페스트](./manifest/sysruna-service.json) · [쇼케이스](https://www.sysruna.com/oss/fromfive?lang=ko)

## 핵심 기능
- 연속 오류 및 비용 임계치 기반 서킷 브레이커와 0-Token 정기 SOP 실행
- 경로 순회(Path Traversal) 방어가 적용된 `action.md` 정적 로더
- 결정론적 재시도 및 예산 가드레일 내장

## 빠른 시작
```bash
git clone https://github.com/Sysruna/fromfive.git
```

## 생태계 호환성 및 라이선스
- **독립 실행 우선**: 다른 모듈 없이 단독으로 설치·실행·검증할 수 있습니다.
- **공통 계약**: Draft 2020-12 JSON Schema(`v0.2.2` 바이트 잠금) 및 RFC 9457 Problem Details 준수.
- **MSA 오케스트레이션**: [`Sysruna/ereon`](https://github.com/Sysruna/ereon) 뒤에 표준 HTTP/MCP 인터페이스로 연결됩니다.
- **라이선스 및 기여**: `Apache-2.0` (`git commit -s` DCO 1.1 서명 필수). 보안 제보: [`SECURITY.md`](./SECURITY.md) / `space@sysruna.com`.
