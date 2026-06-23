from tqcenter import tq

tq.initialize(__file__)
formule_all = tq.formula_get_all(formula_type=1)
# print(formule_all)
for x in formule_all:
    print(x)
    # if x['acCode'][:3] == '21P':
        # print(x)
