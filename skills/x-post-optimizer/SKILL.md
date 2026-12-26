---
name: x-post-optimizer
description: "Writes, reviews and improves X/Twitter posts for reach, plans X posting, and works out why an X account is not growing. Use it for every request that ends in text for X, before the first draft is written: a new tweet, a thread, a release or product announcement, a summary of finished work as a tweet, or a rewrite of a draft. Use it also when the user does not name the skill or the word reach. Triggers: 'tweet yaz', 'tweet metni', 'tweet olarak yaz', 'X için yaz', 'X postu', 'Twitter metni', 'flood yaz', 'duyuru tweeti', 'write a tweet', 'post this on X', 'announce this on Twitter'. Not for reading posts from X, and not for text meant for other places."
license: MIT
metadata:
  author: KilimcininKorOglu
  version: "1.0.0"
  category: writing
---

# X Post Optimizer

Improve X drafts and diagnose stalled accounts using a published reading of X's recommendation code.

**Sources:** carousel by @_sgarbini (https://x.com/_sgarbini/status/2135661813052395989) and the review workflow suggested by @aria_connect (https://x.com/aria_connect/status/2136332394932093432), both December 2026.

**Reliability:** the carousel attributes its numbers to X's public code as of December 2026. They have not been checked independently here and may change. The account examples are anecdotes. Present figures as "according to the source", never as guarantees.

## Pick the mode

- The user asks for a new post and gives no draft: collect the facts from the source (release notes, code, the conversation), write a draft, then apply **Review a draft** to it before you show it. Give the edited version, the two alternative first lines and the posting note. Leave out the verdict and the findings, because the user never saw the first draft.
- The user gives a draft: use **Review a draft**.
- The user asks why they aren't growing: use **Diagnose an account**.
- The user wants a routine: use **Posting plan**.

## Ranking reference

**Selection.** Each time For You is opened, up to 2,800 candidates are scored for that reader and about 35 appear. Old, already seen and blocked posts are filtered out before scoring.

**Action weights.** The predicted chance of each action is multiplied by its weight:

| Predicted action    | Weight |
|---------------------|--------|
| Like                | 0.7    |
| Reply               | 5      |
| Reply from a mutual | 20     |
| Quote               | 7      |
| Link copied         | 20     |

**Multipliers and limits**

| Situation                                                       | Effect                             |
|-----------------------------------------------------------------|------------------------------------|
| Reader follows the author                                       | 100% of score                      |
| Reader doesn't follow the author                                | 75% of score                       |
| Author's second post in one feed                                | 63% of score                       |
| Reply shown to followers                                        | 75% of score                       |
| Reply shown to strangers                                        | Not in For You                     |
| Post older than 48 hours                                        | Not in For You                     |
| Several posts sharing one quoted post, image file or video file | Only the highest-scoring one stays |
| Original posts between mutuals                                  | Boosted since July 2026            |

**Small-account lift.** One fresh post from a smaller account can be lifted into a reader's feed. All of these must hold: at most 50,000 followers, at most 2 hours old, fewer than 200 feed views, and an original post. Likes during those early views improve its chances.

**What likes count.** A like affects ranking only if X served the post in that person's Home feed. Likes from people arriving by direct link, such as from a group chat, don't.

**Visibility penalties**

| Trigger                     | Possible result                  |
|-----------------------------|----------------------------------|
| Bad link in a post          | That post is hidden              |
| Bad link in the pinned post | Account label for one week       |
| Replying too quickly        | Replies hidden or marked as spam |

A labeled account can look normal to its owner, because followers still see its posts.

## Review a draft

Check these three questions first:

1. **Opening:** does the first line stop someone who has never heard of the author? Prefer a concrete problem, number, loss or result. Cut announcements, greetings and throat-clearing.
2. **Scroll-past risk:** which parts would make a reader leave? Look for insider context, vague claims, slow setup, and statements people merely agree with.
3. **Spread:** what gives people a reason to reply, quote, repost or send it to someone?

Then check:

- **Send test:** name who a reader would forward this to and why. If there is no clear answer, the draft needs a sharper use.
- **Usefulness:** can it include something reusable, such as a checklist, script or prompt?
- **Originality:** if it quotes a viral post or reuses its media, suggest an original post that borrows only the format, with the author's own story, figure and image.
- **Question:** if it asks one, would the author's peers enjoy answering it?
- **Links:** flag any that look broken or suspicious.

### Rewrite rules

- Keep the author's voice, language, vocabulary and level of formality.
- Never invent numbers, results, clients or stories. Use a placeholder such as `[your number]` or ask.
- Don't use rage bait, false claims or engagement begging.
- Change only what improves the post. If it is already strong, say so.

### Output

Reply in the language of the draft unless told otherwise:

1. **Verdict:** one sentence.
2. **Findings:** opening, scroll-past risks, spread. Quote the exact words at issue.
3. **Edited version:** ready to paste.
4. **Two alternative first lines.**
5. **Posting note:** timing or format advice, only if relevant.

## Diagnose an account

Ask for recent posts and analytics if they are missing. Start with account health, because content changes won't fix a label.

| Symptom                             | Likely cause                                     | Action                                                                                                                                    |
|-------------------------------------|--------------------------------------------------|-------------------------------------------------------------------------------------------------------------------------------------------|
| Sudden drop, or suspected shadowban | Account label                                    | Have the user open `x.com/i/jf/under_the_hood`, test the links in their bio and pinned post, and slow down replies                        |
| Daily posting, few views            | Too few attempts                                 | Move toward 5 posts a day and judge in batches of 30                                                                                      |
| Many replies, no growth             | Best ideas are buried under other people's posts | Write posts first, limit replies to about 10 relevant people a day, and turn the best reply into a post                                   |
| Likes but no follows or sales       | Agreeable content nobody saves                   | Make useful posts, review bookmarks weekly, and build on the top 3                                                                        |
| Good work, tiny reach               | Written for insiders                             | Reread the last 10 posts as a stranger, lead with the problem or number, and pin a post saying who the author helps, with one real result |
| Followers but no replies            | Few mutuals                                      | List 50 active peers and buyers, follow them, and reply usefully to about 10 a day                                                        |
| Posts fade within an hour           | Poor timing                                      | Find peak hours in X analytics and publish the strongest post as that window opens                                                        |
| Trend posts go nowhere              | Competing with identical quotes                  | Search the niche plus `min_faves:1000`, then reuse the format with original material                                                      |
| Quick likes, then silence           | Likes come from chats                            | Leave like-for-like groups, use chats to compare 3 hooks before posting, and track new followers per post                                 |
| Strong idea flopped once            | Dropped too early                                | Give it three tries, at least a week apart, with a new first line; if one lands, publish a stronger version that day                      |

Report the one to three most likely causes with evidence from the user's data, then the next action for each. Say when the data is too thin to tell.

## Posting plan

- Aim for 5 posts a day, 2 to 3 hours apart. At that pace about 10 posts are live at once, versus 2 at one a day, and 150 are tested in 30 days, versus 30.
- Turn one idea into five angles: story, number, mistake, how-to and opinion.
- Put the strongest post at the start of the busiest window.
- Keep a list of flops worth retrying.
- Scale down if quality drops or the user has less time.

## Source anecdotes

Use these only as illustrations:

- @MaximLevoshin wrote 1,722 posts in 9 weeks, and the top 10 brought 59% of the views.
- He had about 100 followers after 13 years, then gained 193 in one day after writing for strangers.
- He reported a 3-day shadowban after more than 250 replies in a day.
- He reposted an identical four-line post after 9 days: 1,868 views became 176,602, about 94 times more.
- An unnamed client of the carousel's author gained 69.5k followers in 6 weeks, with 179.9k bookmarks.