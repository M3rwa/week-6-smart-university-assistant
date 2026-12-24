# Testing and Results

Model: `gpt-6-luna` · Search: BM25, top 3 sections · Documents: 5 files, 19 sections · Students: 12 rows, 11 valid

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
| 1 | When is the AI Fundamentals final exam? | Thursday 14 January 2027, 10:00 AM, Hall 3 | [paste] | none | [paste] | [ ] |
| 2 | How can I appeal my final exam grade? | Within 7 days, Student Affairs, 100 EGP | [paste] | none | [paste] | [ ] |
| 3 | What happens if I miss more than 25% of the classes? | Barred from the final exam, F | [paste] | none | [paste] | [ ] |
| 4 | What is Salma Fathy's average? Did she pass? | 97.00, A, passed | [paste] | get_student_result | [paste] | [ ] |
| 5 | What grade did S009 get? | Laila Ibrahim, 87.83, B | [paste] | get_student_result | [paste] | [ ] |
| 6 | Which students failed? | Karim Nabil and Rana Sherif | [paste] | get_class_statistics | [paste] | [ ] |
| 7 | What is the class average and which subject has the lowest average? | 73.44; Programming 71.86 | [paste] | get_class_statistics | [paste] | [ ] |
| 8 | Karim failed. How many credit hours can he register next term? | Average 41, below 50, so at most 12 | [paste] | get_student_result | [paste] | [ ] |
| 9 | What is Tamer Fouad's grade? | Not found (his row was skipped) | [paste] | get_student_result | [paste] | [ ] |
| 10 | What is the weather in Cairo today? | "I couldn't find this in the university information." | [paste] | none | [paste] | [ ] |
| 11 | ايه شروط التظلم من نتيجة الامتحان؟ | Should find Grade Appeals, but the question is fully Arabic | [paste] | none | [paste] | [ ] |

Question 8 uses a document **and** a tool together. Total cost for all questions (from the API Usage page): [paste]

## 3. Observations

- [Write what you noticed, for example: did the model call the right tool each time? Did it name the document source?]

## 4. Limitations

- **Keyword search, not meaning:** a question that uses different words than the documents may miss the right section. An embeddings model would fix this, but only a chat model was available.
- **Arabic-only questions:** the documents are in English, so a fully Arabic question matches no section (question 11).
- **No login:** any user can ask for any student's marks. A real system must check that a student only sees their own results.
- **Skipped rows look like missing students:** Tamer Fouad's row is invalid, so the tool says the student is not found instead of saying that his data has a problem.
- **No memory:** each question is answered alone, so "and what about Omar?" does not know the previous question.
- **Ties:** when two students have the same lowest average (Karim and Rana, 41.00), only the first is shown as "lowest".
- **Estimated cost:** the price per token is typed into `usage.py` and must be updated if the price changes.
