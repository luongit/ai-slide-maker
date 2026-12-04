#!/usr/bin/env python3
"""Standalone quiz JSON validator for elearning-quiz (Levels 1, 2, and 3).

Usage:
    python .agents/skills/elearning-quiz/quiz_engine.py <path/to/questions.json>
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


def validate_in_video_question(q: dict) -> list[str]:
    """Validate Level 1 In-Video Interactive Checkpoint question."""
    errors = []
    if not isinstance(q, dict):
        return ["Câu hỏi phải là một JSON object."]

    time_seconds = q.get("time_seconds")
    if not isinstance(time_seconds, int) or time_seconds <= 0:
        errors.append("time_seconds phải là số nguyên dương tính bằng giây.")

    rewind_time = q.get("rewind_time_seconds")
    if not isinstance(rewind_time, int) or rewind_time < 0:
        errors.append("rewind_time_seconds phải là số nguyên không âm.")
    elif isinstance(time_seconds, int) and rewind_time > time_seconds:
        errors.append(f"rewind_time_seconds ({rewind_time}) không được lớn hơn time_seconds ({time_seconds}).")

    if not q.get("title") or not isinstance(q["title"], str):
        errors.append("Thiếu hoặc sai kiểu 'title' (tiêu đề hiển thị trên modal form).")

    q_type = q.get("question_type")
    if q_type not in ["single_choice", "multi_choice"]:
        errors.append(f"question_type '{q_type}' không hợp lệ (chỉ chấp nhận 'single_choice' hoặc 'multi_choice').")

    if not q.get("question_text") or not isinstance(q["question_text"], str):
        errors.append("Thiếu hoặc sai kiểu 'question_text' (phải là chuỗi ký tự không rỗng).")

    options = q.get("options")
    valid_option_ids = set()
    if not isinstance(options, list) or len(options) < 2:
        errors.append("options phải là danh sách ít nhất 2 phương án lựa chọn.")
    else:
        for idx, opt in enumerate(options):
            if not isinstance(opt, dict):
                errors.append(f"Phương án thứ {idx+1} phải là một JSON object.")
                continue
            opt_id = opt.get("id")
            if not opt_id or not isinstance(opt_id, str):
                errors.append(f"Phương án thứ {idx+1} thiếu 'id' hợp lệ (ví dụ: 'A', 'B', 'C', 'D').")
            else:
                valid_option_ids.add(opt_id)
            if not opt.get("text") or not isinstance(opt["text"], str):
                errors.append(f"Phương án thứ {idx+1} thiếu nội dung 'text'.")

    correct_answers = q.get("correct_answers")
    if not isinstance(correct_answers, list) or len(correct_answers) == 0:
        errors.append("correct_answers phải là danh sách chứa ít nhất một mã id phương án đúng (ví dụ: ['A']).")
    else:
        for ans in correct_answers:
            if ans not in valid_option_ids:
                errors.append(f"Đáp án đúng '{ans}' không tồn tại trong danh sách options.")
        if q_type == "single_choice" and len(correct_answers) != 1:
            errors.append(f"Câu hỏi single_choice phải có đúng 1 đáp án đúng (hiện có: {len(correct_answers)}).")

    fail_action = q.get("fail_action")
    if fail_action not in ["rewind", "continue"]:
        errors.append("fail_action phải là 'rewind' hoặc 'continue'.")

    if not q.get("explanation") or not isinstance(q["explanation"], str):
        errors.append("Thiếu hoặc sai kiểu 'explanation' (phải có lời giải thích sư phạm).")

    return errors


def validate_lms_question(q: dict) -> list[str]:
    """Validate Level 2/3 standard LMS question."""
    errors = []
    if not isinstance(q, dict):
        return ["Câu hỏi phải là một JSON object."]

    if not q.get("question_text") or not isinstance(q["question_text"], str):
        errors.append("Thiếu hoặc sai kiểu 'question_text' (phải là chuỗi ký tự không rỗng).")

    q_type = q.get("question_type")
    if q_type not in ["single_choice", "multi_choice"]:
        errors.append(f"question_type '{q_type}' không hợp lệ (chỉ chấp nhận 'single_choice' hoặc 'multi_choice').")

    points = q.get("points")
    if points is not None and (not isinstance(points, (int, float)) or points <= 0):
        errors.append("points phải là số dương lớn hơn 0 (ví dụ: 1.0, 2.0).")

    if not q.get("explanation") or not isinstance(q["explanation"], str):
        errors.append("Thiếu hoặc sai kiểu 'explanation' (phải có lời giải thích sư phạm).")

    options = q.get("options")
    if not isinstance(options, list) or len(options) < 2:
        errors.append("options phải là danh sách ít nhất 2 phương án lựa chọn.")
    else:
        correct_count = 0
        for idx, opt in enumerate(options):
            if not isinstance(opt, dict):
                errors.append(f"Phương án thứ {idx+1} phải là một JSON object.")
                continue
            if not opt.get("text") or not isinstance(opt["text"], str):
                errors.append(f"Phương án thứ {idx+1} thiếu nội dung 'text'.")
            if not isinstance(opt.get("is_correct"), bool):
                errors.append(f"Phương án thứ {idx+1} thiếu hoặc sai kiểu 'is_correct' (phải là boolean).")
            elif opt["is_correct"]:
                correct_count += 1

        if q_type == "single_choice" and correct_count != 1:
            errors.append(f"Câu hỏi single_choice phải có đúng 1 đáp án đúng (hiện có: {correct_count}).")
        elif q_type == "multi_choice" and correct_count < 1:
            errors.append("Câu hỏi multi_choice phải có ít nhất 1 đáp án đúng.")

    return errors


def validate_file(path: Path) -> bool:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:
        print(f"[FAIL] Không đọc được JSON {path}: {exc}", file=sys.stderr)
        return False

    questions = data if isinstance(data, list) else data.get("questions") if isinstance(data, dict) else None
    if not isinstance(questions, list) or len(questions) == 0:
        print(f"[FAIL] {path}: Phải là mảng câu hỏi không rỗng hoặc object có khóa 'questions'.", file=sys.stderr)
        return False

    all_errors = []
    for idx, q in enumerate(questions, start=1):
        errs = validate_in_video_question(q) if (isinstance(q, dict) and "time_seconds" in q) else validate_lms_question(q)
        for e in errs:
            all_errors.append(f"Câu {idx}: {e}")

    if all_errors:
        print(f"[FAIL] {path.name} ({len(all_errors)} lỗi):", file=sys.stderr)
        for e in all_errors:
            print(f"  - {e}", file=sys.stderr)
        return False

    print(f"[PASS] {path.name}: {len(questions)} câu hỏi hợp lệ chuẩn elearning-quiz!")
    return True


def main():
    parser = argparse.ArgumentParser(description="Validate elearning-quiz JSON files.")
    parser.add_argument("files", nargs="+", help="Path(s) to quiz JSON files")
    args = parser.parse_args()
    ok = all(validate_file(Path(f)) for f in args.files)
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
