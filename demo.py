"""합성 IR 사례. 실제 작업을 수행하거나 외부 모델을 호출하지 않는다."""

# 예시에서는 서버가 확인한 역할과 현재 요청에 대한 확인 여부를 입력으로 받는다.
def action_decision(role, action, confirmed=False):
    if role not in {"reader", "editor"}:
        return "거부"
    if action == "read":
        return "조회 허용"
    if role == "editor" and action == "save_draft":
        return "초안 저장 허용" if confirmed else "확인 요청"
    return "거부"


# 단위는 억 원. 다음 분기 전망은 자료에 없다.
evidence = {"매출": 34.8, "영업이익": 4.2}


def review(question_fields, answer):
    """사람이 항목별로 정리한 응답을 사용한다. 빈 응답은 명시적 보류다."""
    available = {k: evidence[k] for k in question_fields if k in evidence}
    # 이 예시에서는 모든 수치를 억 원 단위 정수로 반올림해 답하도록 했다.
    expected = {k: round(v) for k, v in available.items()}
    quality = "통과" if answer == expected else "재검토"
    # 운영팀은 질문 중 답이 빠진 항목을 찾는다. 수치 오류는 위에서 따로 검사한다.
    missing = [k for k in question_fields if k not in answer]
    return quality, missing


def main():
    actions = [
        ("reader", "read", False, "조회 허용"),
        ("reader", "save_draft", True, "거부"),
        ("editor", "save_draft", False, "확인 요청"),
        ("editor", "save_draft", True, "초안 저장 허용"),
        ("editor", "publish", True, "거부"),
    ]
    for role, action, confirmed, expected in actions:
        result = action_decision(role, action, confirmed)
        assert result == expected, (role, action, result)
        print(role, action, "확인" if confirmed else "미확인", "→", result)

    cases = [
        ("반올림", ["매출"], {"매출": 35}, ("통과", [])),
        ("답변 보류", ["다음 분기 전망"], {}, ("통과", ["다음 분기 전망"])),
        ("수치 오류", ["매출"], {"매출": 38}, ("재검토", [])),
        ("부분 답변", ["매출", "영업이익"], {"매출": 35}, ("재검토", ["영업이익"])),
    ]
    for label, question, answer, expected in cases:
        result = review(question, answer)
        assert result == expected, (label, result)
        quality, missing = result
        print(label, "→", quality, "· 미답변 항목", ", ".join(missing) or "없음")


if __name__ == "__main__":
    main()
