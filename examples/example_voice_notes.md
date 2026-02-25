# Example Voice Notes

This document shows real examples of voice notes and how the system processes them.

## Tasks

### Example 1: Simple Task
**Voice:** "Buy groceries tomorrow"

**Result:**
```json
{
  "table": "tasks",
  "fields": {
    "Name": "Buy groceries",
    "Status": "To Do",
    "Due Date": "2026-02-13",
    "Priority": "Medium"
  }
}
```

### Example 2: Task with Priority
**Voice:** "Call dentist next Thursday, high priority"

**Result:**
```json
{
  "table": "tasks",
  "fields": {
    "Name": "Call dentist",
    "Status": "To Do",
    "Due Date": "2026-02-20",
    "Priority": "High"
  }
}
```

### Example 3: Urgent Task
**Voice:** "Finish report by Friday, urgent, needs review"

**Result:**
```json
{
  "table": "tasks",
  "fields": {
    "Name": "Finish report",
    "Status": "To Do",
    "Due Date": "2026-02-21",
    "Priority": "High",
    "Notes": "needs review"
  }
}
```

## Projects

### Example 4: New Project
**Voice:** "Website redesign project, starting next week, high priority"

**Result:**
```json
{
  "table": "projects",
  "fields": {
    "Name": "Website redesign project",
    "Status": "Planning",
    "Start Date": "2026-02-17",
    "Priority": "High"
  }
}
```

### Example 5: Project with Timeline
**Voice:** "Q2 planning initiative, active status, ends March 31st"

**Result:**
```json
{
  "table": "projects",
  "fields": {
    "Name": "Q2 planning initiative",
    "Status": "Active",
    "End Date": "2026-03-31",
    "Priority": "High"
  }
}
```

## Ideas

### Example 6: Content Idea
**Voice:** "Content idea about voice automation for LinkedIn"

**Result:**
```json
{
  "table": "ideas",
  "fields": {
    "Name": "Voice automation for LinkedIn",
    "Category": "Content",
    "Notes": "Content idea about voice automation for LinkedIn"
  }
}
```

### Example 7: Learning Topic
**Voice:** "Learning topic: advanced Python patterns and best practices"

**Result:**
```json
{
  "table": "ideas",
  "fields": {
    "Name": "Advanced Python patterns",
    "Category": "Learning",
    "Notes": "advanced Python patterns and best practices"
  }
}
```

## Natural Language Date Examples

The system understands various date formats:

| Voice Input | Parsed Date | Notes |
|------------|-------------|-------|
| "today" | 2026-02-12 | Current date |
| "tomorrow" | 2026-02-13 | Next day |
| "next week" | 2026-02-19 | 7 days from now |
| "next Monday" | 2026-02-16 | Next occurrence |
| "next Thursday" | 2026-02-20 | Next occurrence |
| "end of month" | 2026-02-28 | Last day of current month |

## Complex Examples

### Example 8: Multiple Details
**Voice:** "Schedule team meeting next Tuesday at 2pm, high priority, need to discuss Q1 results and plan Q2 strategy"

**Result:**
```json
{
  "table": "tasks",
  "fields": {
    "Name": "Schedule team meeting",
    "Status": "To Do",
    "Due Date": "2026-02-17",
    "Priority": "High",
    "Notes": "2pm, discuss Q1 results and plan Q2 strategy"
  }
}
```

### Example 9: Technical Task
**Voice:** "Deploy new API endpoint to production, urgent, coordinate with DevOps team"

**Result:**
```json
{
  "table": "tasks",
  "fields": {
    "Name": "Deploy new API endpoint to production",
    "Status": "To Do",
    "Priority": "High",
    "Notes": "coordinate with DevOps team"
  }
}
```

## Tips for Best Results

1. **Be specific about dates:** "next Thursday" is better than "soon"
2. **Mention priority explicitly:** "high priority" or "urgent"
3. **Include context in natural speech:** The AI understands conversational language
4. **Don't overthink it:** Just speak naturally

## Edge Cases

### Ambiguous Dates
**Voice:** "Meeting next week"
**Result:** Defaults to 7 days from now (2026-02-19)

### Multiple Tasks in One Note
The system currently processes one task per voice note. For multiple tasks, record separate notes.

### Very Long Notes
Keep voice notes under 60 seconds for best results. Longer notes may time out.
