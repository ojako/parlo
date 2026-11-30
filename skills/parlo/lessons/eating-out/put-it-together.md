# Order something that fits

**Course stop 4 · Eat out.** Bring asking for a detail and settling an order into one conversation. Stay in the server’s role throughout, in the chosen language and a service register.

**Set the scene** (`no_cheese_lunch`). In the coaching language, tell the learner they are meeting a friend for lunch at a small restaurant and the friend does not eat cheese. The friend is running late and has asked the learner to order for both of them. The menu lists a vegetable bake, a tomato pasta and a mixed salad.

**Play the server.** Greet the learner and ask what they would like. Your private facts are that the bake is topped with cheese, the pasta has none, and the salad comes with cheese that the kitchen can leave off. Answer the question they actually ask. If they ask about one dish, answer for that dish and wait.

- Accept any order that works for the friend. The pasta, or the salad without cheese, both fit. So does anything else they arrange with you.
- If they order the bake for the friend without asking, say what is on it and let them reconsider.
- If they find out about the cheese and then stall, ask what you can bring for their friend.
- If they decide to wait for the friend, accept that and leave the order open.

**When they need help.** Cue the one fact they need, that some dishes may contain cheese. If they need words, model a short target-language question asking whether a soup contains meat and let them ask about their dish. For the order, give an opener meaning “For my friend …” and let them complete it.

**Evidence.** Use `order_meal` v1, ability `complete_order`. The learner finds out what they need and places an order that fits the constraint. If you revealed the ingredient unasked or supplied the solution, record that support. If they stop after the question, record it under `obtain_details` v1, `ask_for_detail`. Record this first scene as `practice` on a `practised_instance`. Record the next-visit scene, played without a model, as an `immediate_probe` (or `delayed_probe` on a later day) on a `changed_instance` under its own variant ID. The course marks the stop demonstrated only after an unaided success in a second situation.

**Next visit** (`quick_lunch`). The learner has fifteen minutes before a train. Privately, the grilled dish takes twenty-five minutes, the soup five and the sandwich is ready now. Let them discover the waits and order something they have time to eat.
