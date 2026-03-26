
# Network Diagram Assignment  

**Course:** Project Management  
**Student:** Naira Khergiani  
**Topic:** PDM & ADM Network Diagrams + Critical Path Analysis  
**Tool:** Mermaid Diagrams (VS Code)

---

## 1. Introduction

This document presents the Activity-on-Node (PDM) and Activity-on-Arrow (ADM) network diagrams for the provided project activity list.  
It includes:

- Forward pass and backward pass values  
- Slack calculations  
- Critical path identification  
- Fully labeled diagrams  
- A legend explaining all abbreviations  

---

## 2. Legend (Terminology)

```ES = Early Start  
EF = Early Finish  
LS = Late Start  
LF = Late Finish  
Slack = Total Float  
[CRITICAL] = Activity is on the Critical Path  
```

---

## 3. Activity-on-Node (PDM) Diagram

```mermaid
%% LEGEND:
%% ES = Early Start
%% EF = Early Finish
%% LS = Late Start
%% LF = Late Finish
%% Slack = Total Float
%% [CRITICAL] = Activity on the Critical Path

flowchart TD
    classDef critical fill=#ffcccc,stroke=#ff0000,stroke-width=2px;

    A["A (2)\nES0 EF2\nLS0 LF2\nSlack0"]:::critical
    B["B (2)\nES0 EF2\nLS7 LF9\nSlack7"]
    C["C (3)\nES0 EF3\nLS1 LF4\nSlack1"]
    D["D (4)\nES2 EF6\nLS2 LF6\nSlack0"]:::critical
    E["E (5)\nES2 EF7\nLS10 LF15\nSlack8"]
    F["F (3)\nES2 EF5\nLS9 LF12\nSlack7"]
    G["G (6)\nES3 EF9\nLS4 LF10\nSlack1"]
    H["H (6)\nES6 EF12\nLS6 LF12\nSlack0"]:::critical
    I["I (2)\nES9 EF11\nLS10 LF12\nSlack1"]
    J["J (3)\nES12 EF15\nLS12 LF15\nSlack0"]:::critical

    A --> D --> H --> J
    B --> E
    B --> F --> J
    C --> G --> I --> J
```

---

## 4. Activity-on-Arrow (ADM) Diagram

```mermaid
flowchart LR
    classDef critical stroke=#ff0000,stroke-width=2px,color=#ff0000;

    E1(("1")) -->|A (2)| E2(("2")):::critical
    E1 -->|B (2)| E3(("3"))
    E1 -->|C (3)| E4(("4"))

    E2 -->|D (4)| E5(("5")):::critical
    E5 -->|H (6)| E6(("6")):::critical

    E3 -->|E (5)| E7(("7"))
    E3 -->|F (3)| E8(("8"))

    E4 -->|G (6)| E9(("9"))
    E9 -->|I (2)| E10(("10"))

    %% Dummies to join F, H, I before J
    E8 -->|dummy| E11(("11"))
    E6 -->|dummy| E11
    E10 -->|dummy| E11

    E11 -->|J (3)| E12(("12")):::critical
```

---

## 5. Critical Path Summary

The critical path is:

### **A → D → H → J**

This path has:

- **Zero slack**

- **Longest total duration: 15 time units**
- **Direct impact on project completion**

---

## 6. Conclusion

Both diagrams clearly illustrate the project’s logical structure and timing constraints.  
The PDM diagram highlights the critical path visually, while the ADM diagram shows event sequencing and dummy activities required for proper dependency representation.

This submission includes all required CPM components:

- Forward pass  
- Backward pass  
- Slack  
- Critical path  
- PDM diagram  
- ADM diagram  
- Legend and explanations  
