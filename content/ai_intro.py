"""Introduction to AI engineering: what the discipline is, and the small pieces of
mathematics that its algorithms are built from, written as Python. Original content."""
import dsl


def build():
    c = dsl.new_course("ai-intro", "Introduction to AI engineering",
                       "What AI engineers build and are responsible for, and the maths inside a learning algorithm, in code.", prefix="ai", subject="concept")
    a = dsl.Author(c)
    S = lambda k: "ai.s%s" % k
    a.unit("ai1", "The discipline")

    # ------------------------------------------------------------------ S1
    a.section("What AI engineering is", "Describe the job, the life of an AI system, and which kind of problem calls for which kind of model.")

    a.qcomp("role", "Distinguish AI engineering from research and analysis",
        recap="AI engineering is the work of turning models into dependable software: integrating them into applications, automating the pipeline around them, and running them in production. Research invents methods; analysis explains data; engineering ships and operates.",
        pages=[("concept", "An engineering discipline", """
Three jobs sit close together and are often confused.

- **Research** asks whether a new method works at all. Its output is a paper or a prototype.
- **Data analysis** asks what happened and why. Its output is an explanation or a dashboard.
- **AI engineering** asks how to make a model useful and dependable inside a product. Its output is a running system.

An AI engineer spends most of the time on what surrounds the model: getting data in, calling the model from an application, testing its behaviour, deploying it, watching it in production, and keeping cost and latency acceptable.

That is why an AI engineering degree is mostly software engineering, data, systems and mathematics, with models in the middle."""),
               ("example", "Worked example: one project, three roles", """
A company wants to predict which trial users will convert.

- The **analyst** studies last year's trials and reports that users who invite a teammate convert four times as often.
- A **researcher** might test whether a new model family beats the standard ones on this kind of data.
- The **AI engineer** builds the service: a nightly job that assembles features from the CRM, a model that scores every trial, an API the sales tool calls, tests that fail the build if accuracy drops, and alerts when the input data changes shape.

If the score is wrong for a week and nobody notices, that is an engineering failure, not a modelling one.""")],
        questions=[
            ("A team has a churn model that works well in a notebook. Which task is most clearly AI engineering work?",
             ["Wrapping the model in a service the CRM can call, with tests and monitoring", "Proving a new theorem about the model's convergence", "Writing a report on why customers churned last quarter", "Designing the company's pricing tiers"], 0,
             "Getting a working model into a dependable, monitored service that other software calls is the core of the job."),
            ("Which output best describes what an AI engineer is accountable for?",
             ["A system that keeps working in production", "A slide deck of findings", "A published paper", "A list of survey responses"], 0,
             "Engineering is judged by whether the system runs reliably for its users, not by a one-off result."),
            ("A model's accuracy quietly falls for two weeks because an upstream field changed format. Which missing practice would have caught it soonest?",
             ["Monitoring of inputs and predictions in production", "A longer training run", "A larger model", "More slides in the launch review"], 0,
             "Monitoring detects that live data or outputs have drifted from what the model was built on. Training harder does not reveal a broken input."),
            ("Why does an AI engineering curriculum include so much software engineering, data management and systems work?",
             ["Because most of the effort in a real AI system is in what surrounds the model", "Because models are no longer needed", "Because mathematics is not used in AI", "Because engineers do not evaluate models"], 0,
             "Data pipelines, integration, testing, deployment and operations make up most of a production system."),
            ("Which statement separates research from engineering most accurately?",
             ["Research shows a method can work; engineering makes it work repeatedly, for real users, within limits", "Research uses data; engineering does not", "Engineering never involves experiments", "Research is always done after deployment"], 0,
             "Engineering adds the requirements of reliability, cost, speed and maintenance to something already shown to be possible."),
        ])

    a.qcomp("life", "Describe the life cycle of an AI system", prereqs=[S("1.role")],
        recap="An AI system moves through a loop: define the problem, gather and prepare data, train, evaluate on data the model has not seen, deploy, then monitor and feed what you learn back in.",
        pages=[("concept", "A loop, not a line", """
1. **Define the problem.** What decision will the output change, and how will you know it helped?
2. **Collect and prepare data.** Usually the largest share of the work.
3. **Train** a model on one part of the data.
4. **Evaluate** it on a part it has never seen. A model scored on its own training data looks better than it is.
5. **Deploy** it where the product can call it.
6. **Monitor** it. The world changes, and a model's accuracy decays when the data it sees drifts from the data it learned from.

Monitoring feeds back into data collection and retraining, which is why it is drawn as a loop."""),
               ("example", "Worked example: lead scoring", """
- **Problem**: sales can call 200 leads a day and there are 3,000. Rank them.
- **Data**: two years of leads with source, company size, pages viewed, and whether they bought.
- **Train**: fit on the first 18 months.
- **Evaluate**: on the last 6 months, do the top-ranked 200 contain more buyers than a random 200?
- **Deploy**: a nightly job writes a score to each lead in the CRM.
- **Monitor**: track the share of top-ranked leads that convert. When a new ad channel starts sending a different kind of lead, that share drops and retraining is triggered.

Evaluating on the later months matters: it imitates how the model will really be used, on leads from after it was trained.""")],
        questions=[
            ("Why is a model evaluated on data that was held back from training?",
             ["To estimate how it will perform on new cases it has not seen", "To make training faster", "To reduce the amount of data stored", "Because training data is always wrong"], 0,
             "A model can memorise its training data. Held-out data shows whether it generalises."),
            ("A model was accurate at launch and is much less accurate a year later, with no code changes. The most likely cause is:",
             ["The live data has drifted away from the data it was trained on", "The model forgot its training", "Evaluation was done on held-out data", "The model was deployed"], 0,
             "Customer behaviour, products and channels change. A fixed model slowly stops matching them, which is why monitoring and retraining exist."),
            ("Which stage usually takes the largest share of effort in a real project?",
             ["Collecting and preparing data", "Choosing the model's name", "Pressing the train button", "Writing the launch announcement"], 0,
             "Finding, cleaning, joining and validating data dominates most projects."),
            ("Which comes first in a well-run project?",
             ["Stating what decision the model's output will change and how success is measured", "Deploying a model", "Tuning the model's settings", "Buying more computing power"], 0,
             "Without a defined decision and a success measure, there is nothing to evaluate against."),
            ("What does monitoring feed back into?",
             ["Data collection and retraining", "Nothing; it is the final step", "Only the marketing plan", "Only the original problem statement, which never changes"], 0,
             "Monitoring closes the loop: what is observed in production drives new data and new training."),
        ])

    a.qcomp("fit", "Match a business problem to a kind of AI task", prereqs=[S("1.role")],
        recap="Predicting a category is classification. Predicting a number is regression. Finding groups with no labels is clustering. Ranking items for a person is recommendation. Producing new text or images is generation.",
        pages=[("concept", "Five shapes of problem", """
Most applied problems are one of these:

- **Classification**: which category? Will this customer churn, yes or no. Is this message spam.
- **Regression**: what number? Next month's revenue. Expected order value.
- **Clustering**: which natural groups exist? Segments nobody has defined yet. There are no right answers to learn from.
- **Recommendation**: which items for this person, in what order? Next product, next article.
- **Generation**: produce new content. Draft a reply, summarise a call.

The first two learn from examples that carry the right answer, called **supervised** learning. Clustering has no answers to learn from and is **unsupervised**.

Naming the task correctly decides everything after it: what data you need and how you measure success."""),
               ("example", "Worked example: one CRM, five tasks", """
- "Will this trial convert?" Yes or no: **classification**.
- "How much will this account spend next year?" A number: **regression**.
- "What kinds of customers do we actually have?" No labels: **clustering**.
- "Which three add-ons should we show this customer?" Ranked items: **recommendation**.
- "Write a first draft of the renewal email." New text: **generation**.

A useful test: write down what one row of the answer looks like. A label, a number, a group, a ranked list, or a document.""")],
        questions=[
            ("Predicting the dollar value of a customer's next order is:",
             ["Regression", "Classification", "Clustering", "Generation"], 0, "The answer is a number on a continuous scale, so it is regression."),
            ("Deciding whether an incoming support ticket is urgent or not urgent is:",
             ["Classification", "Regression", "Clustering", "Recommendation"], 0, "The answer is one of a fixed set of categories."),
            ("A marketer has 50,000 customers and no predefined segments, and wants to discover groups with similar behaviour. That is:",
             ["Clustering", "Classification", "Regression", "Generation"], 0, "There are no labels to learn from. Finding structure without labels is clustering, an unsupervised task."),
            ("Choosing which five articles to show each newsletter subscriber, in order, is:",
             ["Recommendation", "Regression", "Clustering", "Classification"], 0, "The output is a ranked list of items personalised to each person."),
            ("Which pair are both supervised learning tasks?",
             ["Classification and regression", "Clustering and classification", "Clustering and generation", "Regression and clustering"], 0, "Both learn from examples that include the correct answer. Clustering has no correct answers to learn from."),
            ("Producing a summary of a recorded sales call is:",
             ["Generation", "Classification", "Regression", "Clustering"], 0, "The output is new text that did not exist before."),
        ])

    a.qcomp("resp", "Recognise an AI engineer's responsibilities", prereqs=[S("1.life")],
        recap="Shipping a model makes you responsible for how it behaves: measuring it honestly, handling personal data properly, checking it treats groups fairly, and being able to explain and switch off what you built.",
        pages=[("concept", "What you answer for", """
A model in production makes or shapes decisions about people. Four responsibilities come with that.

- **Honest evaluation.** Measure on data the model has not seen, with a metric that matches the real goal. If 2% of customers churn, a model that always says "will not churn" is 98% accurate and useless.
- **Privacy.** Use personal data only for what it was collected for, keep only what is needed, and control who can reach it.
- **Fairness.** A model trained on past decisions repeats their biases. Check performance separately for the groups it affects.
- **Accountability.** Someone must be able to say why the system did what it did, and there must be a way to override or disable it.

These are engineering requirements with tests and owners, in the same sense that security is."""),
               ("example", "Worked example: an accuracy figure that hides the problem", """
A fraud model is reported as 99% accurate. Fraud is 1% of transactions.

A model that flags nothing at all is also 99% accurate. The headline number says nothing about whether fraud is being caught.

The honest questions are: of the real fraud cases, what share did it catch? Of the cases it flagged, what share were really fraud? Those two figures, not overall accuracy, describe a model for a rare event.""")],
        questions=[
            ("Only 3% of leads convert. A model predicts 'will not convert' for every lead. Its accuracy is 97%. What does this show?",
             ["Accuracy alone can hide a useless model when one outcome is rare", "The model is excellent", "The data must be wrong", "Accuracy is the best metric for rare events"], 0,
             "The model never identifies a single converting lead. With rare outcomes you must look at how many of the real cases are found."),
            ("A hiring model is trained on ten years of past hiring decisions. The main fairness risk is that it will:",
             ["Reproduce whatever bias was in those past decisions", "Run too slowly", "Use too little memory", "Refuse to make predictions"], 0,
             "A model learns the patterns in its training data, including unfair ones. Performance should be checked for each affected group."),
            ("Customer emails were collected to send order receipts. Using them to train an unrelated model without further basis mainly raises a question of:",
             ["Privacy and purpose: data used beyond what it was collected for", "Model accuracy", "Server capacity", "Code style"], 0,
             "Personal data should be used for the purpose it was collected for, and only as much as is needed."),
            ("Which is the best reason to keep a way to override or switch off a deployed model?",
             ["So that harm can be stopped quickly when the model misbehaves", "So that it trains faster", "So that fewer tests are needed", "So that monitoring can be removed"], 0,
             "Accountability includes the ability to intervene. A system nobody can stop is not under control."),
            ("An engineer reports a model's score measured on the same data it was trained on. Why is this a problem?",
             ["It overstates how well the model will do on new cases", "It understates performance", "Training data cannot be scored", "It is slower than using new data"], 0,
             "The model has already seen those examples. Honest evaluation uses data held back from training."),
        ])

    # ------------------------------------------------------------------ S2
    a.unit("ai2", "The mathematics inside")
    a.section("Mathematics as algorithms", "Write the three calculations a simple learning algorithm is made of: a weighted sum, an error measure, and an update step.")

    a.comp("dot", "Score with a weighted sum", prereqs=[S("1.fit")],
        recap="A linear model multiplies each input by a weight and adds the results. Mathematicians call that a dot product. In code it is a loop over two lists of the same length.",
        recap_code='features = [2, 0, 5]\nweights = [3, 10, 1]\ntotal = 0\nfor i in range(len(features)):\n    total += features[i] * weights[i]\nprint(total)',
        pages=[("concept", "The dot product", """
A lead visited the pricing page 3 times, opened 5 emails and has 40 employees. A scoring rule gives 10 points per pricing visit, 2 per open and 0.5 per employee.

[[score = 3*10 + 5*2 + 40*0.5 = 60]]

Pair each feature with its weight, multiply, add. With vectors [[x]] and [[w]] this is written [[w * x]], the **dot product**, and it is the core calculation of linear models and of every layer in a neural network.

Linear algebra studies this operation. In code it is the accumulator loop you already know, over two lists at once.""",
             'features = [3, 5, 40]\nweights = [10, 2, 0.5]\n\nscore = 0\nfor i in range(len(features)):\n    score += features[i] * weights[i]\nprint(score)'),
            ("example", "Worked example: as a function, with a bias", """
Models usually add a constant, the **bias**, after the weighted sum. `zip` pairs the two lists so no index is needed.""",
             'def predict(features, weights, bias):\n    total = bias\n    for x, w in zip(features, weights):\n        total += x * w\n    return total\n\nprint(predict([3, 5, 40], [10, 2, 0.5], -20))\nprint(predict([0, 0, 0], [10, 2, 0.5], -20))')],
        predicts=['xs = [1, 2, 3]\nws = [4, 0, -1]\ntotal = 0\nfor i in range(len(xs)):\n    total += xs[i] * ws[i]\n    print(total)'],
        fam=dict(title="$fn",
            prompt="Write a function `$fn($args)` that returns $what.\n\n$ex",
            solution="$sol", guided="$gui", calls=["$t1", "$t2", "$t3", "$t4"],
            hints=["This is an accumulator: start a total, then add one product per position.",
                   "Loop over the positions with `range(len(...))`, or pair the lists with `zip`.", "$h3"],
            explain="$exp",
            variants=[dict(fn="score", args="features, weights", what="the sum of each feature multiplied by the weight in the same position", ex="`score([3, 5], [10, 2])` is `40`.",
                           sol="def score(features, weights):\n    total = 0\n    for i in range(len(features)):\n        total += features[i] * weights[i]\n    return total\n",
                           gui="def score(features, weights):\n    total = 0\n    for i in range(len(features)):\n        total += ____\n    return ____\n",
                           t1="score([3, 5], [10, 2])", t2="score([], [])", t3="score([1, 1, 1], [0.5, 0.25, 0.25])", t4="score([2, -3, 4], [1, 2, 0])",
                           h3="Inside the loop: `total += features[i] * weights[i]`.", exp="One product per position, accumulated. An empty input gives 0 because the loop never runs."),
                      dict(fn="order_value", args="quantities, prices", what="the total value of an order: each quantity times the price in the same position, added up", ex="`order_value([2, 1], [30, 100])` is `160`.",
                           sol="def order_value(quantities, prices):\n    total = 0\n    for q, p in zip(quantities, prices):\n        total += q * p\n    return total\n", gui="",
                           t1="order_value([2, 1], [30, 100])", t2="order_value([], [])", t3="order_value([0, 0, 5], [9, 9, 9])", t4="order_value([1, 2, 3, 4], [10, 20, 30, 40])",
                           h3="Inside the loop add `quantity * price` for that position.", exp="The same dot product, with different names."),
                      dict(fn="predict", args="features, weights, bias", what="the bias plus the sum of each feature times its weight", ex="`predict([2, 3], [5, 1], 10)` is `23`.",
                           sol="def predict(features, weights, bias):\n    total = bias\n    for x, w in zip(features, weights):\n        total += x * w\n    return total\n", gui="",
                           t1="predict([2, 3], [5, 1], 10)", t2="predict([], [], 7)", t3="predict([1, 1], [2.5, -2.5], 0)", t4="predict([4, 0, 2], [3, 100, -1], -5)",
                           h3="Start the total at `bias` instead of 0, then add each `x * w`.", exp="Starting the accumulator at the bias adds it exactly once."),
                      dict(fn="similarity", args="a, b", what="the dot product of two lists of numbers of equal length", ex="`similarity([1, 0, 2], [3, 5, 1])` is `5`.",
                           sol="def similarity(a, b):\n    total = 0\n    for i in range(len(a)):\n        total += a[i] * b[i]\n    return total\n", gui="",
                           t1="similarity([1, 0, 2], [3, 5, 1])", t2="similarity([0, 0], [9, 9])", t3="similarity([2], [8])", t4="similarity([1, -1, 1, -1], [1, 1, 1, 1])",
                           h3="Add `a[i] * b[i]` for every position `i`.", exp="A large dot product means the two vectors point the same way, which is why it is used to compare them.")]))

    a.comp("loss", "Measure a model's error", prereqs=[S("2.dot")],
        recap="A loss function turns a set of predictions and the true values into one number: how wrong the model is. Mean squared error averages the squared differences.",
        recap_code='actual = [10, 20]\npredicted = [12, 17]\ntotal = 0\nfor i in range(len(actual)):\n    total += (predicted[i] - actual[i]) ** 2\nprint(total / len(actual))',
        pages=[("concept", "One number for how wrong", """
To improve a model you first need to measure how bad it is. A **loss function** does that.

**Mean squared error**: for each case take prediction minus actual, square it, then average.

[[MSE = ((p_1 - y_1)^2 + ... + (p_n - y_n)^2) / n]]

Squaring makes every error positive and punishes large misses much more than small ones. Being off by 10 costs 100; being off by 1 costs 1.

Training a model means changing its weights to make this number smaller. Statistics supplies the measure; calculus, next, supplies the way to reduce it.""",
             'actual = [100, 150, 200]\npredicted = [110, 140, 230]\n\ntotal = 0\nfor i in range(len(actual)):\n    error = predicted[i] - actual[i]\n    total += error ** 2\nprint(total / len(actual))'),
            ("example", "Worked example: comparing two forecasts", """
The forecast with the lower loss is the better one by this measure. B is close every time; A is close twice and far off once, and squaring makes that one miss expensive.""",
             'def mse(actual, predicted):\n    total = 0\n    for y, p in zip(actual, predicted):\n        total += (p - y) ** 2\n    return total / len(actual)\n\nsales = [100, 150, 200]\nprint(mse(sales, [100, 150, 260]))\nprint(mse(sales, [110, 160, 190]))')],
        predicts=['ys = [2, 4]\nps = [3, 1]\nfor y, p in zip(ys, ps):\n    print((p - y) ** 2)'],
        fam=dict(title="$fn",
            prompt="Write a function `$fn(actual, predicted)` that returns $what. Both lists have the same length and are not empty.\n\n$ex",
            solution="$sol", guided="$gui", calls=["$t1", "$t2", "$t3", "$t4"],
            hints=["Work out the error for one position first: prediction minus actual.", "$h2", "$h3"],
            explain="$exp",
            variants=[dict(fn="mse", what="the mean squared error: the average of the squared differences", ex="`mse([10, 20], [12, 17])` is `6.5`.",
                           sol="def mse(actual, predicted):\n    total = 0\n    for i in range(len(actual)):\n        total += (predicted[i] - actual[i]) ** 2\n    return total / len(actual)\n",
                           gui="def mse(actual, predicted):\n    total = 0\n    for i in range(len(actual)):\n        total += ____\n    return total / ____\n",
                           t1="mse([10, 20], [12, 17])", t2="mse([5, 5, 5], [5, 5, 5])", t3="mse([0], [3])", t4="mse([1, 2, 3, 4], [2, 2, 5, 0])",
                           h2="Square each error and add it to a running total.", h3="After the loop divide the total by the number of cases, `len(actual)`.",
                           exp="Each squared difference is accumulated, then divided by the count. Squaring happens before averaging."),
                      dict(fn="mae", what="the mean absolute error: the average size of the differences, ignoring sign", ex="`mae([10, 20], [12, 17])` is `2.5`.",
                           sol="def mae(actual, predicted):\n    total = 0\n    for i in range(len(actual)):\n        total += abs(predicted[i] - actual[i])\n    return total / len(actual)\n", gui="",
                           t1="mae([10, 20], [12, 17])", t2="mae([5, 5, 5], [5, 5, 5])", t3="mae([0], [-3])", t4="mae([1, 2, 3, 4], [2, 2, 5, 0])",
                           h2="`abs(...)` removes the sign of each error. Add those to a running total.", h3="After the loop divide the total by `len(actual)`.",
                           exp="Absolute error treats a miss of 10 as ten times a miss of 1, where squared error treats it as a hundred times."),
                      dict(fn="rmse", what="the root mean squared error: the square root of the average squared difference", ex="`rmse([0, 0], [3, 3])` is `3.0`.",
                           sol="def rmse(actual, predicted):\n    total = 0\n    for i in range(len(actual)):\n        total += (predicted[i] - actual[i]) ** 2\n    return (total / len(actual)) ** 0.5\n", gui="",
                           t1="rmse([0, 0], [3, 3])", t2="rmse([5, 5, 5], [5, 5, 5])", t3="rmse([10, 20], [14, 17])", t4="rmse([1, 1, 1, 1], [2, 0, 3, 1])",
                           h2="Build the mean squared error first: square each error, total them, divide by the count.", h3="Then take the square root of that mean with `** 0.5`.",
                           exp="Taking the root puts the loss back in the same units as the thing being predicted."),
                      dict(fn="worst_miss", what="the largest absolute difference between a prediction and its actual value", ex="`worst_miss([10, 20], [12, 15])` is `5`.",
                           sol="def worst_miss(actual, predicted):\n    worst = 0\n    for i in range(len(actual)):\n        miss = abs(predicted[i] - actual[i])\n        if miss > worst:\n            worst = miss\n    return worst\n", gui="",
                           t1="worst_miss([10, 20], [12, 15])", t2="worst_miss([5, 5, 5], [5, 5, 5])", t3="worst_miss([0], [-3])", t4="worst_miss([1, 2, 3, 4], [2, 2, 9, 0])",
                           h2="Keep the largest miss seen so far, starting from 0.", h3="For each position compute `abs(predicted[i] - actual[i])` and replace the best-so-far if it is bigger.",
                           exp="This is the find-the-largest pattern applied to errors. An average can hide one very bad prediction; this cannot.")]))

    a.comp("step", "Improve a parameter with a gradient step", prereqs=[S("2.loss")],
        recap="The gradient says how the loss changes if a weight increases. Move the weight a small step in the opposite direction and the loss goes down. Repeating that is gradient descent.",
        recap_code='w = 0.0\nx, y = 2, 10\ngradient = 2 * (w * x - y) * x\nw = w - 0.1 * gradient\nprint(w)',
        pages=[("concept", "Downhill, one step at a time", """
A one-weight model predicts [[p = w*x]]. For one example its squared error is [[(w*x - y)^2]].

Calculus gives the slope of that error with respect to w, the **gradient**:

[[gradient = 2*(w*x - y)*x]]

If the gradient is positive, raising w makes the error worse, so lower it. If negative, raise it. In both cases:

[[w_new = w - rate * gradient]]

The **learning rate** sets the step size. Repeat for many steps and w settles where the error is smallest. That loop is **gradient descent**, and it is how nearly every modern model is trained.

You will derive the gradient yourself in Calculus I. Here you use it.""",
             'w = 0.0\nx, y = 2, 10\nrate = 0.1\n\nfor step in range(5):\n    gradient = 2 * (w * x - y) * x\n    w = w - rate * gradient\n    print(step, round(w, 4))'),
            ("example", "Worked example: averaging the gradient over several examples", """
With several data points, average their gradients, then take one step. The true relationship here is y = 3x, and w moves towards 3.""",
             'def step(w, xs, ys, rate):\n    total = 0\n    for x, y in zip(xs, ys):\n        total += 2 * (w * x - y) * x\n    gradient = total / len(xs)\n    return w - rate * gradient\n\nw = 0.0\nfor i in range(4):\n    w = step(w, [1, 2, 3], [3, 6, 9], 0.05)\n    print(round(w, 4))')],
        predicts=['w = 1.0\nx, y = 1, 3\ngradient = 2 * (w * x - y) * x\nprint(gradient)\nw = w - 0.5 * gradient\nprint(w)'],
        fam=dict(title="$fn",
            prompt="$task\n\n$ex",
            solution="$sol", guided="$gui", calls=["$t1", "$t2", "$t3", "$t4"],
            hints=["$h1", "$h2", "$h3"], explain="$exp",
            variants=[dict(fn="step", task="For the model `p = w * x`, write a function `step(w, xs, ys, rate)` that averages the gradient `2 * (w * x - y) * x` over all the examples and returns the updated weight `w - rate * gradient`.", ex="`step(0, [1, 2], [2, 4], 0.1)` is `1.0`.",
                           sol="def step(w, xs, ys, rate):\n    total = 0\n    for i in range(len(xs)):\n        total += 2 * (w * xs[i] - ys[i]) * xs[i]\n    gradient = total / len(xs)\n    return w - rate * gradient\n",
                           gui="def step(w, xs, ys, rate):\n    total = 0\n    for i in range(len(xs)):\n        total += ____\n    gradient = total / len(xs)\n    return ____\n",
                           t1="step(0, [1, 2], [2, 4], 0.1)", t2="step(2, [1, 2], [2, 4], 0.1)", t3="step(5, [1], [3], 0.25)", t4="step(1, [1, 2, 3], [3, 6, 9], 0.05)",
                           h1="Three stages: total the per-example gradients, divide by the count, then update.", h2="Per example the gradient is `2 * (w * x - y) * x`.", h3="Return `w - rate * gradient`. Subtract, because you move against the slope.",
                           exp="When w is already right (the second test) every gradient is 0 and w does not move."),
                      dict(fn="gradient", task="For the model `p = w * x`, write a function `gradient(w, xs, ys)` that returns the average of `2 * (w * x - y) * x` over all the examples.", ex="`gradient(0, [1, 2], [2, 4])` is `-10.0`.",
                           sol="def gradient(w, xs, ys):\n    total = 0\n    for i in range(len(xs)):\n        total += 2 * (w * xs[i] - ys[i]) * xs[i]\n    return total / len(xs)\n", gui="",
                           t1="gradient(0, [1, 2], [2, 4])", t2="gradient(2, [1, 2], [2, 4])", t3="gradient(4, [1, 2], [2, 4])", t4="gradient(1, [3], [0])",
                           h1="An accumulator over the examples, then an average.", h2="Add `2 * (w * xs[i] - ys[i]) * xs[i]` for each position.", h3="Divide the total by `len(xs)` and return it.",
                           exp="The sign tells you which way to move: negative means w is too small, positive means it is too large, zero means it is right."),
                      dict(fn="step_bias", task="A model predicts the same value `b` for every case. Its gradient for one example is `2 * (b - y)`. Write a function `step_bias(b, ys, rate)` that averages that gradient over all the values in `ys` and returns `b - rate * gradient`.", ex="`step_bias(0, [4, 6], 0.25)` is `2.5`.",
                           sol="def step_bias(b, ys, rate):\n    total = 0\n    for y in ys:\n        total += 2 * (b - y)\n    gradient = total / len(ys)\n    return b - rate * gradient\n", gui="",
                           t1="step_bias(0, [4, 6], 0.25)", t2="step_bias(5, [4, 6], 0.25)", t3="step_bias(10, [2], 0.5)", t4="step_bias(1, [1, 2, 3, 6], 0.1)",
                           h1="Same three stages: total the gradients, average, update.", h2="Per example add `2 * (b - y)`.", h3="Return `b - rate * gradient`.",
                           exp="The best constant prediction is the mean of the data. At b = 5 with values 4 and 6 the gradient is 0."),
                      dict(fn="train", task="For the model `p = w * x`, write a function `train(w, xs, ys, rate, steps)` that performs `steps` gradient-descent updates and returns the final weight. One update: average `2 * (w * x - y) * x` over the examples, then `w = w - rate * gradient`.", ex="`train(0, [1, 2], [2, 4], 0.1, 2)` is `1.5`.",
                           sol="def train(w, xs, ys, rate, steps):\n    for s in range(steps):\n        total = 0\n        for i in range(len(xs)):\n            total += 2 * (w * xs[i] - ys[i]) * xs[i]\n        w = w - rate * total / len(xs)\n    return w\n", gui="",
                           t1="train(0, [1, 2], [2, 4], 0.1, 2)", t2="train(0, [1, 2], [2, 4], 0.1, 0)", t3="train(2, [1, 2], [2, 4], 0.1, 5)", t4="train(0, [1, 2, 3], [3, 6, 9], 0.05, 3)",
                           h1="A loop inside a loop: the outer one repeats the update, the inner one totals the gradients.", h2="Reset the gradient total to 0 at the start of every update.", h3="After the inner loop: `w = w - rate * total / len(xs)`. Return `w` after the outer loop.",
                           exp="Each pass uses the w from the pass before. Zero steps returns w unchanged.")]))

    return a.finish()
