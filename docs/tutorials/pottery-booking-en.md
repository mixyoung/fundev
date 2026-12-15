# Build a pottery class booking app with Fundev

[Back to Fundev](../../README_EN.md) · [Setup](../../README_EN.md#install) · [简体中文](pottery-booking.md)

A class has 12 seats and 11 confirmed bookings. Two students try to book the last seat at the same time. Who gets it? If the instructor submits the same cancellation twice, could two people get off the waitlist?

In this tutorial, you’ll take those questions from the initial request through design review, a working preview, and a repeatable integration test. You’ll use Fundev’s standard workflow and make two decisions along the way.

**What you’ll build.** Students can book a class, join or leave a waitlist, cancel a booking, and check their status. Instructors can see the roster and the waitlist in order. Leave payments and text notifications out of the first release.

## Set up the project

You’ll need Python 3.10 or later, [uv](https://docs.astral.sh/uv/), and a [supported coding tool](../HOST_MATRIX.md). Run the following commands in a terminal. If you already have Fundev, skip the first line.

```bash
uv tool install fundev
fundev --version
```

Start in an empty directory so you can follow the example without affecting an existing project.

```bash
mkdir pottery-booking
cd pottery-booking
fundev
```

Choose **This project only**, select your coding tool, and press Enter. Open the `pottery-booking` directory in that tool, reload the project if prompted, and start a new session.

Use `fundev` for this walkthrough. The shorter `fundev-jam` workflow combines frontend and backend work and doesn’t pause for a separate preview review.

| Tool | How to start a session |
| --- | --- |
| DeepSeek Harness | Choose `fundev` from the skills menu. With the plugin enabled, you can also prefix your request with `/fundev` |
| Claude Code | Type `/fundev` followed by your request |
| Codex desktop | Type `/`, select `fundev`, and paste the request |
| Codex CLI | Type `$fundev` followed by your request at the Codex prompt |
| WorkBuddy | Start a task in the authorized project directory and begin with `fundev:` |
| ZCode | Type `/skill fundev` followed by your request |

If you want native commands, status checks, or write controls in DeepSeek Harness, enable the [DSH plugin](../DSH_PLUGIN.md) first. In ZCode, review and trust workspace hooks in settings before relying on them.

## 1. Define the booking rules

Use the entry point for your coding tool and send this request.

```text
Build a mobile-friendly booking app for a pottery studio. Each class has 12 seats.
Once a class fills up, let students join a waitlist. When someone cancels,
give the seat to the first person in line. Students can check or cancel their
bookings. Instructors can see the roster and the waitlist in order.
Leave payments and text notifications out of the first release.

First, look at how similar booking systems handle full classes and cancellations.
List the decisions you need me to make.
```

**Pay attention to the questions your agent asks.** Does “first come, first served” mean the time someone tapped the button or the order in which the server recorded the requests? Two phones may disagree about the time. Use the server’s order for this example.

> A student can have only one active entry per class. Tapping Book twice must never take a second seat. Once the class fills up, use the order recorded by the server for the waitlist. Students can leave the waitlist without changing the relative order of everyone else.

Open the `*-research.md` file in `output/`. Check that it covers seat allocation, duplicate requests, and what happens when someone leaves the waitlist.

## 2. Review the plan

Your agent will write three documents in `output/`. Pick one rule and trace it across all three.

| File | What to look for when one seat remains |
| --- | --- |
| Requirements, `*-prd.md` | Of two simultaneous requests, one gets the seat and the other joins the waitlist. |
| Architecture, `*-architecture.md` | How does the server keep two requests from claiming the same seat? How does it handle retries? |
| UI design, `*-uiux.md` | The confirmed student sees class details. The other student sees their position on the waitlist. |

**This is the first approval.** If the documents disagree, ask for a revision before moving on.

> The requirements say students move off the waitlist automatically, but the instructor screen has an “Approve” button. Remove that step. Update the documents and show me what changed.

Once the plan looks right, approve the current revision. If the tool presents a review screen or asks for approval in the dashboard, complete that step. With the DSH plugin, a chat reply alone doesn’t record approval.

After approval, look for `proposal.md` and `tasks.md` in the new folder under `.fundev/changes/`. Check that the tasks cover booking, waitlisting, cancellation, automatic promotion, the instructor’s roster, and tests for simultaneous and repeated requests.

## 3. Try the interface as a student and an instructor

Ask your agent to run the frontend and give you a preview URL. Use sample data for three classes. One has open seats, one has just filled up, and one already has a waitlist.

| Action | Expected result |
| --- | --- |
| Book an open class | You see “Booked” and a way to cancel. |
| Join a full class with no waitlist | You see “First on the waitlist” and can tell you don’t have a seat yet. |
| Join a class with two people waiting | You see “Third on the waitlist” and can leave the queue. |
| Switch to the instructor view | The roster and waitlist appear separately. The seat count excludes students on the waitlist. |

If both outcomes show “Request submitted,” try this feedback.

> I can’t tell whether I should show up for class. Put “Booked” or my position on the waitlist directly below the class name. Make the distinction clear without relying on color. Update the design and show me the revised preview at phone width.

**Approve the preview after you’ve tried it.** Your agent can then connect the backend. Sample data is useful for reviewing the screens. The next step tests what the server actually saves.

## 4. Test the last seat

Use a separate test class with 11 confirmed students. Ask your agent to run this scenario.

```text
Write a repeatable integration test. Reset the test class to 11 confirmed
bookings and an empty waitlist before each run. Use separate accounts for
Alex and Sam. Send their booking requests for the same class concurrently.
Capture both responses, booking IDs, the roster, and the waitlist in order.
Check the stored records and reload both students’ views to verify the result.
```

The following **expected results** assume Alex wins the seat. If Sam wins, swap the two names.

| Action | Confirmed | Waitlist | What to check |
| --- | ---: | --- | --- |
| Start the test | 11 | Empty | Exactly one seat is open. |
| Alex and Sam book concurrently | 12 | Sam | Alex is on the roster. Sam appears only on the waitlist. |
| Sam taps Book again | 12 | Sam | Sam has one entry and keeps the same position. |
| Jordan joins the waitlist | 12 | Sam, Jordan | Jordan is second. |
| Cancel Alex’s booking | 12 | Jordan | Sam takes the seat. Alex is off the roster. |
| Resend the cancellation for the same booking ID | 12 | Jordan | Neither list changes. |
| Reload the instructor and student views | 12 | Jordan | All views match the stored records. |

Jordan is the key to testing retries. With only one person waiting, a bug that promotes a second student on a duplicate cancellation might go unnoticed.

Test leaving the queue separately. Reset the class to full capacity and have Sam, Jordan, and Morgan join the waitlist in that order. When Jordan leaves, Sam should still be first and Morgan should move up to second. The roster should stay the same.

If a check fails, keep the failing test, fix the implementation, and rerun it from the same starting state. Compare names and booking IDs as well as counts. A class can have exactly 12 students and still have given the seat to the wrong person.

## 5. Review the handoff

Run `fundev web` from the project root to inspect progress and test results in the local dashboard. Ask your agent to prepare the handoff.

> For each booking rule, show me the test, its latest result, and the report path. Include instructions for starting the app, resetting the test class, and rerunning the concurrency and cancellation tests. List anything you haven’t tested. Deliver a local build and wait for my approval before publishing it.

**Acceptance checklist**

- [ ] A class never exceeds 12 confirmed students. No student holds two seats.
- [ ] Students can tell whether they have a seat. Their view matches the instructor’s.
- [ ] A cancellation promotes exactly one person. Retrying it leaves both lists unchanged.
- [ ] When someone leaves the waitlist, everyone else keeps their relative position.
- [ ] You can start a new session or restart the app and reproduce the tests from the instructions.

## Resume work or change a rule

**Coming back tomorrow?** Reopen the project and ask your agent to read `.fundev/SESSION_BRIEF.md` and summarize where you stopped and which decisions are pending. The saved state is in `.fundev/workflow-state.json`, tasks are under `.fundev/changes/`, and documents and reports are in `output/`.

**Changing the cutoff?** Suppose the studio stops filling seats automatically two hours before class. Decide what should happen at exactly two hours. Ask your agent to revise the affected documents and tasks, get the necessary approvals, and test cancellations 121, 120, and 119 minutes before class.

**Can’t edit files in DSH?** Ask the agent to run `fundev_status` to check the active task and stage. If the new session has no task, start one with `/fundev` and your request. Checking status alone won’t start a task. [See the plugin guide and screenshots](../DSH_PLUGIN.md)

[Back to Fundev](../../README_EN.md) · [Standard workflow and JAM](../WORKFLOW_GUIDE_EN.md) · [Installation options](../INSTALL_OPTIONS.md) · [Tool-specific instructions](../HOST_USAGE_GUIDE.md)
