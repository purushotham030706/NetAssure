import re

with open('backend/tests/test_ingestion_api.py', 'r', encoding='utf-8') as f:
    text = f.read()

text = text.replace(
'''    assert stmts_data["parser_type"] is None
    assert stmts_data["statement_count"] == 0
    assert stmts_data["statements"] == []''',
'''    assert stmts_data["parser_type"] == "GENERIC_TEXT"
    assert stmts_data["statement_count"] == 2
    assert len(stmts_data["statements"]) == 2'''
)

with open('backend/tests/test_ingestion_api.py', 'w', encoding='utf-8') as f:
    f.write(text)
