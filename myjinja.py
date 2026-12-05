from jinja2 import Template


with open('jinjatem') as f:
    print(Template(f.read()).render(
        interfaceid =' 1/2',
        vlan = '30'
    ))


