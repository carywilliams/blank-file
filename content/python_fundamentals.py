import dsl
import u1
import u2


def build():
    course = dsl.new_course("py-fund", "Python fundamentals",
                            "From first statements to functions and debugging, practised on marketing and CRM data.")
    a = dsl.Author(course)
    u1.add(a)
    u2.add(a)
    return a.finish()
