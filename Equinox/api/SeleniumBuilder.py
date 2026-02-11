from io import StringIO
from selenium.webdriver.common.keys import Keys

class JsonStep:
    def __init__(self, _json, target, cmd, value, sequence):
        self.Dicokeys = {13: Keys.ENTER, 9: Keys.TAB,17 : Keys.CONTROL}
        self.Json = _json
        self.Action = target
        self.Command = cmd
        self.Value = value
        self.Sequence = sequence
        self.EventCmd = {
            "click": "\t\tactions.move_to_element(elem)\n\t\tactions.click()\n",
            "assign": "\t\tactions.move_to_element(elem)\n\t\tactions.click()\n\t\tactions.send_keys('{kwargs}')\n",
            "touche": "\t\tactions.send_keys('{kwarg}')\n"

        }
        self.MethodScript = StringIO()

    def build_method(self):
        self.MethodScript.write("\n\tdef test_sequence" + str(self.Sequence) + "(self):\n")
        self.MethodScript.write("\t\tactions = self.ActionChains(self.driver)\n")
       # self.MethodScript.write("\t\tif self.driver.page_source.find('" + self.Action + "') < 0:\n")
       # self.MethodScript.write("\t\t\tself.driver.save_screenshot('fail.png')\n")
       # self.MethodScript.write("\t\t\tself.fail('"+self.Action+" introuvable dans la page !')\n")
        self.MethodScript.write("\t\telem = self.driver.find_element_by_css_selector('" + self.Action + "')\n")
  
        if self.Command == "assign":
            self.MethodScript.write(self.EventCmd[self.Command].format(kwargs=(self.Value)))
        elif self.Command == "touche":
            self.MethodScript.write(self.EventCmd[self.Command].format(kwargs=(self.Dicokeys[self.Value])))
        else:
            self.MethodScript.write(self.EventCmd[self.Command])
        self.MethodScript.write("\t\tactions.perform()\n")


class SeleniumBuilder:
    def __init__(self, testObj):
        self.Scenario = testObj

        self.PythonScript = StringIO()

    def create_header(self):
        self.PythonScript.write("import unittest\n\n")
        self.PythonScript.write("class idUserAndIdTest(unittest.TestCase):\n")
        self.PythonScript.write("\t@classmethod\n")
        self.PythonScript.write("\tdef setUpClass(cls):\n")
        self.PythonScript.write("\t\tfrom selenium.webdriver.remote.webdriver import WebDriver\n")
        self.PythonScript.write("\t\tfrom selenium.webdriver.common.desired_capabilities import DesiredCapabilities\n")
        self.PythonScript.write("\t\tfrom selenium.webdriver.common.action_chains import ActionChains\n")
        self.PythonScript.write("\t\tfrom selenium.common.exceptions import NoSuchElementException\n\n")
        self.PythonScript.write("\t\tcls.ActionChains = ActionChains\n")
        self.PythonScript.write("\t\tcls.NoSuchElementException = NoSuchElementException\n")
        self.PythonScript.write('\t\tcls.driver = WebDriver("http://longchicken.cloudapp.net:4444/wd/hub",desired_capabilities=DesiredCapabilities.CHROME)\n')
        self.PythonScript.write("\t\tcls.driver.get('" + self.Scenario.url_depart + "')\n")
        self.PythonScript.write("\t\tcls.driver.set_window_size(1920,1080)\n")
        self.PythonScript.write("\t\tcls.driver.implicitly_wait(15)\n")

    def create_methods(self):
        sequence = 0
        for stepJs in self.Scenario.etapes:
            jstep = JsonStep(stepJs, stepJs.cible, stepJs.commande, stepJs.valeur, stepJs.sequence)
            jstep.build_method()
            self.PythonScript.write(jstep.MethodScript.getvalue())

    def create_footer(self):
        self.PythonScript.write("\n\t@classmethod\n")
        self.PythonScript.write("\tdef tearDownClass(cls):\n")
        self.PythonScript.write("\t\tcls.driver.quit()\n\n\n")
        self.PythonScript.write("""unittest.TextTestRunner(verbosity=2,failfast=True).run(unittest.TestLoader().loadTestsFromTestCase(idUserAndIdTest))""")

    def obtenir_script(self):
        self.create_header()
        self.create_methods()
        self.create_footer()
        return self.PythonScript.getvalue()

    def save_script(self):
        file = open("testUnit.py", "w", encoding='utf-8')
        file.write(self.PythonScript.getvalue())
        file.close()

