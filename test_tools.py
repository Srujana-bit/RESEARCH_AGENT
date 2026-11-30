from tools import web_search, read_page

print(web_search("latest uses of AI in farming"))
print("-----")
print(read_page("https://en.wikipedia.org/wiki/Machine_learning")[:500])