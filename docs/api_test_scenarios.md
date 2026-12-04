### **Health API**

Test ID | Scenario | Expected result

API_001 | Valid health request | 200

API_002 | Verify response schema | All required fields present

API_003 | Verify application status | healthy

### **Document ingestion API**

Test ID | Scenario | Expected result

API_004 | Upload valid PDF | 201

API_005 | Upload valid TXT | 201

API_006 | Upload unsupported file | 415

API_007 | Upload empty file | 422

API_008 | Upload corrupted PDF | 422

API_009 | Upload duplicate document | Defined duplicate handling

API_010 | Upload without file | 422

API_011 | Upload oversized document | 413

### **Document retrieval API**

Test ID | Scenario | Expected result

API_012 | Retrieve all documents | 200

API_013 | Retrieve documents when empty | Empty list

API_014 | Verify document response schema | Correct fields and types

API_015 | Verify pagination | Correct page and record count

### **Chat API**

Test ID | Scenario | Expected result

API_016 | Submit valid question | 200

API_017 | Submit empty question | 422

API_018 | Submit missing question | 422

API_019 | Submit numeric question | 422

API_020 | Submit very long question | 422 if above limit

API_021 | Ask unrelated question | Appropriate refusal

API_022 | Ask question based on missing document | No fabricated answer

API_023 | Verify source references | Correct source metadata

API_024 | Verify response schema | Correct fields and types

### **Evaluation API**

Test ID | Scenario | Expected result

API_025 | Trigger valid evaluation | 202

API_026 | Submit invalid dataset | 422 or 404, as contracted

API_027 | Submit unsupported provider | 422

API_028 | Submit missing dataset | 422

API_029 | Verify evaluation run ID | Unique valid identifier

API_030 | Verify evaluation status | Valid status