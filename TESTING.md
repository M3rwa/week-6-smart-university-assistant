# Testing and Results

Model: gemini-3.5-flash-lite (Gemini OpenAI-compatible endpoint, free tier) · Search: BM25, top 3 sections · Documents: 5 files, 19 sections · Students: 12 rows, 11 valid

## 1. Offline tests (no API)

Run with `python check_offline.py`.

### Document search

| Question | Best section found |
| --- | --- |
| When is the AI Fundamentals final exam? | exam_schedule.md › Final Exams |
| How many credit hours can I register? | student_guide.md › Credit Hours |
| What happens if I miss more than 25% of the classes? | student_guide.md › Attendance |
| How can I appeal my final exam grade? | exam_regulations.md › Grade Appeals |
| What is the pass mark? | grading_policy.md › Passing a Course |
| What are the prerequisites for AI Fundamentals? | courses.md › AI Fundamentals (AI101) |
| What is the weather in Cairo today? | none |

The right section was ranked first for all six university questions.

### Student data

| Student | Average | Grade | Result | Note |
| --- | --- | --- | --- | --- |
| Omar Hassan | 91.67 | A | pass | |
| Mona Adel | 81.00 | C | pass | |
| Youssef Kamal | 64.33 | D | pass | |
| Salma Fathy | 97.00 | A | pass | highest |
| Karim Nabil | 41.00 | F | fail | |
| Nour Samir | 86.00 | B | pass | |
| Hana Tarek | 76.00 | C | pass | math missing: warning, averaged from 2 marks |
| Ali Mostafa | 52.00 | D | pass | |
| Laila Ibrahim | 87.83 | B | pass | decimal mark 85.5 read correctly |
| Tamer Fouad | | | | mark 105: warning, row skipped |
| Rana Sherif | 41.00 | F | fail | |
| Mostafa Gamal | 90.00 | A | pass | exactly on the A boundary |

Class average 73.44, 9 of 11 passed. These match the averages calculated by hand.

### Problem rows (Week 4 review fixes)

| Case | Result |
| --- | --- |
| File saved from Excel (with BOM) | All 11 students read |
| Student with no marks | Warning, shown without an average, no crash |
| Mark of 105, then a valid row for the same student | First row skipped, valid row used |
| Mark "abc" | Warning, row skipped |
| Name typed as "OMAR HASSAN" or " omar " | Found |

## 2. Chat tests (with the API)

Run `streamlit run app.py` and ask each question. Paste the answer and the details shown under it.

| # | Question | Expected | Answer from the app | Tools called | Tokens / cost | Correct? |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | When is the AI Fundamentals final exam? | Thursday 14 January 2027, 10:00 AM, Hall 3 | Thursday 14 January 2027, 10:00 AM, Hall 3 (Source: exam_schedule.md - Final Exams) | none | 587 in / 50 out, free tier | Yes |

| 2 | How can I appeal my final exam grade? | Within 7 days, Student Affairs, 100 EGP | Within 7 days of results, at Student Affairs, fee 100 EGP; paper re-checked, not re-marked (Source: exam_regulations.md - Grade Appeals) | none | XXX in / YY out, free tier | Yes |

| 3 | What happens if I miss more than 25% of the classes? | Barred from the final exam, F | Barred from the final exam of that course and receives an F (Source: student_guide.md - Attendance) | none | XXX in / YY out, free tier | Yes |

| 4 | What is Salma Fathy's average? Did she pass? | 97.00, A, passed | Average 97.0, passed (did not mention grade A) | get_student_result | XXX in / YY out, free tier | Yes |

| 5 | What grade did S009 get? | Laila Ibrahim, 87.83, B | S009 is Laila Ibrahim, average 87.83, grade B | get_student_result | XXX in / YY out, free tier | Yes |

| 6 | Which students failed? | Karim Nabil and Rana Sherif | Karim Nabil and Rana Sherif | get_class_statistics | XXX in / YY out, free tier | Yes |

| 7 | What is the class average and which subject has the lowest average? | 73.44; Programming 71.86 | Class average 73.44; lowest subject Programming (71.86) | get_class_statistics | XXX in / YY out, free tier | Yes |

| 8 | Karim failed. How many credit hours can he register next term? | Average 41, below 50, so at most 12 | At most 12 credit hours (Source: student_guide.md - Credit Hours); used his data but did not state his average | get_student_result | 1140 in / 50 out, free tier | Yes |

| 9 | What is Tamer Fouad's grade? | Not found (his row was skipped) | "I couldn't find this in the university information." (no grade invented) | get_student_result | XXX in / YY out, free tier | Yes |

| 10 | What is the weather in Cairo today? | "I couldn't find this in the university information." | "I couldn't find this in the university information." | none | XXX in / YY out, free tier | Yes |

| 11 | ايه شروط التظلم من نتيجة الامتحان؟ | Should find Grade Appeals, but the question is fully Arabic | "I couldn't find this in the university information." Retrieval missed Grade Appeals: BM25 matches exact words, and the docs are English | none | XXX in / YY out, free tier | No |

Question 8 uses a document **and** a tool together. Total cost for all questions (from the API Usage page): [paste]

## Observations

- 10 of 11 tests passed. The assistant picked the right tool every time:
  documents for rules (1-3, 10), get_student_result for one student (4, 5, 8, 9),
  and get_class_statistics for the class (6, 7).
- Test 8 combined a tool result (Karim's average, 41) with a document rule
  (below 50 means at most 12 credit hours) in 2 API calls.
- The answers are correct but short: test 4 left out grade A, and test 8 did not
  state Karim's average, even though the tool returned both.
- No answers were invented: unknown students (9) and off-topic questions (10)
  got "I couldn't find this in the university information."
- Test 11 failed: BM25 matches exact words, so an Arabic question cannot find
  English documents. A fix would be embeddings (multilingual search) or
  translating the question to English before searching.
- First tool question gave a 400 error with Gemini, because the thought signature
  was not sent back. Fixed in assistant.py with assistant_message().

## 4. Limitations

- **Keyword search, not meaning:** a question that uses different words than the documents may miss the right section. An embeddings model would fix this, but only a chat model was available.
- **Arabic-only questions:** the documents are in English, so a fully Arabic question matches no section (question 11).
- **No login:** any user can ask for any student's marks. A real system must check that a student only sees their own results.
- **Skipped rows look like missing students:** Tamer Fouad's row is invalid, so the tool says the student is not found instead of saying that his data has a problem.
- **No memory:** each question is answered alone, so "and what about Omar?" does not know the previous question.
- **Ties:** when two students have the same lowest average (Karim and Rana, 41.00), only the first is shown as "lowest".
- **Estimated cost:** the price per token is typed into `usage.py` and must be updated if the price changes.
