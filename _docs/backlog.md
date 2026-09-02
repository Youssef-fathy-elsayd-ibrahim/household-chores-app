# Backlog

## Task 1: Create Chore model

- [x] Confirm the Django app that owns chore functionality.
- [x] Define the `Chore` model with a title and description.
- [x] Add due date and completion status fields.
- [x] Add points and recurrence fields.
- [x] Add an assignee relationship that can support family members.
- [x] Add created and updated timestamps.
- [x] Configure useful model ordering and string representation.
- [x] Create and apply migrations.
- [x] Add model tests for required fields and default values.

## Task 2: Create admin interface

- [x] Register the `Chore` model in Django admin.
- [x] Configure list columns for title, assignee, due date, and status.
- [x] Add filters for completion status and recurrence.
- [x] Add search by chore title and description.
- [x] Configure admin form field grouping and date inputs.
- [x] Verify a parent can create, edit, and delete chores in admin.

## Task 3: Create chore list page

- [x] Add a URL for the chore list.
- [x] Create a view that retrieves chores in a stable order.
- [x] Create the base template and chore list template.
- [x] Display title, assignee, due date, points, and status.
- [x] Add clear empty and error states.
- [x] Add status filtering for pending and completed chores.
- [x] Add view tests for the list response and displayed chores.

## Task 4: Create form for adding chores

- [x] Create a `ModelForm` for allowed chore fields.
- [x] Add a URL and view for creating chores.
- [x] Build the add-chore template with validation messages.
- [x] Validate required fields and due-date input.
- [x] Redirect to the chore list after a successful save.
- [x] Add a link from the list page to the add form.
- [x] Add tests for valid submissions and invalid submissions.

## Task 5: Mark chores completed

- [x] Add a completion endpoint for a chore.
- [x] Restrict completion to an allowed household member.
- [x] Protect the endpoint with authentication and CSRF validation.
- [x] Update completion status and completion timestamp.
- [x] Add a completion control to each pending chore.
- [x] Update the list page after completion.
- [x] Add tests for successful completion and unauthorized access.

## Later backlog

- [x] Add parent and child household roles.
- [ ] Add email/password and Google sign-in. Email/password is implemented; Google OAuth needs provider credentials and configuration.
- [x] Add household invitations by email and invite link.
- [x] Add manual assignment and automatic chore rotation.
- [x] Add recurring chore instance generation.
- [x] Add email and in-app reminders.
- [x] Add automatic badges and progress history.



[ I’ll read the existing `plan.md` and nearby project conventions, then turn those five milestones into small, actionable backlog items.

Searched for files matching `**/plan.md`, 1 match

The project contains the plan at `_docs/plan.md`; I’m opening that file now so the backlog reflects its actual scope rather than only the shorthand task list.

Read 

The plan confirms the broader product scope, while your five tasks define the first implementation slice. I’ll create `_docs/backlog.md` with small checklist items, keeping the MVP sequence focused on chores before accounts, reminders, rewards, and reporting.

Created 

Created backlog.md with small implementation tasks for all five planned tasks, plus the remaining features as a later backlog.

Made changes. ]