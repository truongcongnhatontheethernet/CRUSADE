#include <iostream>

#include "fstream"
#include <cstdio>
#include <cstring>
#include <iomanip>
#include <iostream>
#include <sstream>
#include <string>
#include <vector>

#define LEN 1001
using namespace std;

#define NULL_TERMINATOR '\0'
const char *delim = " \n";

// MSSV : 25120405

const char generalType[] = "AG";
const char types[] = "VAK";
const int v = 2;
const float a = 1.5;
const int k = 3;

const float h[] = {.5, 1, 1.5, 2};
const int p = 30;

class Soldier {

protected:
  string code;
  double attack, defense;
  bool equipped;
  int strength;

public:
  // Soldier() = default;
  Soldier(string code, double attack, double defense, bool equipped,
          int strength) {

    this->code = code;
    this->attack = attack;
    this->defense = defense;
    this->equipped = equipped;
    this->strength = strength;
  }

  virtual ~Soldier() = default;

  string getCode() const { return code; }
  double getAttack() const { return attack; }
  double getDefense() const { return defense; }
  bool isEquipped() const { return equipped; }
  int getStrength() const { return strength; }

  virtual string typeCode() const = 0;

  virtual double attackFactor() const = 0;
  virtual double defenseFactor() const = 0;

  void applyGeneral(double generalFactor) {
    attack *= generalFactor;
    defense *= generalFactor;
    if (isEquipped()) {

      attack *= attackFactor();
      defense *= defenseFactor();
    }
  }

  bool beats(const Soldier &other) const {
    return (defense > other.attack) && (attack >= other.defense);
  }

  void weaken(double p) {
    attack = (p > attack) ? 0 : attack - p;
    defense = (p > defense) ? 0 : defense - p;
  }

  virtual string toString() const {

    stringstream ss;

    ss << typeCode() << " " << getCode() << " " << fixed << setprecision(2)
       << attack << " " << defense << " ";

    if (isEquipped())
      ss << "YES";
    else
      ss << "NO";

    ss << " " << strength;

    return ss.str();
  }
};

class Valiant : public Soldier {

private:
public:
  Valiant(string code, double attack, double defense, bool equipped,
          int strength)
      : Soldier(code, attack, defense, equipped, strength) {}

  string typeCode() const override { return "V"; }
  double attackFactor() const override { return 1; }
  double defenseFactor() const override { return v; }
};
class Archer : public Soldier {

public:
  Archer(string code, double attack, double defense, bool equipped,
         int strength)
      : Soldier(code, attack, defense, equipped, strength) {}

  string typeCode() const override { return "A"; }
  double attackFactor() const override { return a; }
  double defenseFactor() const override { return 1; }
};
class Knight : public Soldier {

public:
  Knight(string code, double attack, double defense, bool equipped,
         int strength)
      : Soldier(code, attack, defense, equipped, strength) {}

  string typeCode() const override { return "K"; }
  double attackFactor() const override { return k; }
  double defenseFactor() const override { return k; }
};

class General : public Soldier {

private:
  double experience;

public:
  General(string code, double attack, double defense, bool equipped,
          int strength, double experience)
      : Soldier(code, attack, defense, equipped, strength) {
    this->experience = experience;
  }

  double getExperience() const { return experience; }
  string typeCode() const override { return "AG"; }
  double attackFactor() const override { return 1; }
  double defenseFactor() const override { return 1; }

  double armyFactor() const {
    float hTemp = h[0];
    if (experience > 0 && experience <= 2)
      hTemp = h[1];
    if (experience > 2 && experience <= 5)
      hTemp = h[2];
    if (experience > 5)
      hTemp = h[3];

    return hTemp;
  }

  string toString() const override {
    stringstream ss;

    ss << Soldier::toString() << " " << fixed << setprecision(2) << experience;

    return ss.str();
  }
};

class Army {

private:
  string name;
  General *general;
  vector<Soldier *> soldiers;

public:
  Army() {
    name = "";
    general = nullptr;
  };
  ~Army() {
    delete general;
    for (auto i : soldiers)
      delete i;
  }

  void resetSS(stringstream &is) {
    is.clear();
    is.str("");
  }

  void read(istream &is) {
    Soldier *newRecruit = nullptr;

    stringstream ss;
    string line;

    int n = 0;
    string code = "";
    double attack = 0;
    double defense = 0;
    bool equipped = false;
    string strEquipped = "";
    int strength = 0;

    if (getline(is, line)) {

      int posN = line.rfind(" ") + 1;

      name = line.substr(0, posN - 2 + 1);
      ss.str(line.substr(posN, line.size() - posN));
      ss >> n;
    }
    // read general's info
    if (getline(is, line)) {
      resetSS(ss);

      ss.str(line);
      double experience = 0;

      ss >> code >> std::ws;
      ss >> code >> attack >> defense >> strEquipped >> strength >> experience;

      equipped = (strEquipped == "YES") ? true : false;

      if (general)
        delete general;
      general =
          new General(code, attack, defense, equipped, strength, experience);
      n--;
    }

    while (n--) {
      if (!getline(is, line))
        break;
      resetSS(ss);
      ss.str(line);
      newRecruit = nullptr;
      char type;
      ss >> type;

      ss >> code >> attack >> defense >> strEquipped >> strength;
      equipped = (strEquipped == "YES") ? true : false;

      if (type == types[0])
        newRecruit = new Valiant(code, attack, defense, equipped, strength);
      if (type == types[1])
        newRecruit = new Archer(code, attack, defense, equipped, strength);
      if (type == types[2])
        newRecruit = new Knight(code, attack, defense, equipped, strength);
      if (newRecruit) {
        newRecruit->applyGeneral(general->armyFactor());
        soldiers.push_back(newRecruit);
      }
    }
  }
  void print(ostream &os) {
    stringstream ss;

    ss << name << " " << size() << "\n";

    ss << general->toString() << "\n";
    for (int i = 0; i < soldiers.size(); i++) {
      ss << soldiers[i]->toString() << "\n";
    }

    os << ss.str();
  }

  string getName() const { return name; }

  General *getGeneral() const { return general; }

  const vector<Soldier *> &getSoldier() const { return soldiers; }

  int size() const { return (general != nullptr) + soldiers.size(); }
};

class Battle {
private:
  Army *first, *second;
  // first : ben A, second : ben B

public:
  Battle(Army *first, Army *second) {
    this->first = first;
    this->second = second;
  }

  void run(ostream &os) {

    stringstream ss;
    first->print(os);
    second->print(os);

    int pFirst = 0;
    int pSecond = 0;

    int cntRound = 1;

    Soldier *teamA = nullptr, *teamB = nullptr, *winner = nullptr;
    Army *wonArmy = nullptr;
    ss << "BATTLE\n";

    while (pFirst < first->size() && pSecond < second->size()) {

      ss << "DUEL" << " " << cntRound << " ";

      teamA = (pFirst < first->size() - 1) ? first->getSoldier()[pFirst]
                                           : first->getGeneral();
      teamB = (pSecond < second->size() - 1) ? second->getSoldier()[pSecond]
                                             : second->getGeneral();

      ss << teamA->getCode() << " ";
      ss << teamB->getCode() << " ";

      winner = whoWins(teamA, teamB);

      if (winner) {
        char winTeam;
        winner->weaken(p);

        winTeam = (winner == teamA) ? 'A' : 'B';
        ss << winTeam << " " << fixed << setprecision(2) << winner->getAttack()
           << " " << winner->getDefense() << "\n";

        if (winTeam == 'A')
          pSecond++;
        else
          pFirst++;

      } else {
        pFirst++;
        pSecond++;

        ss << "NONE\n";
      }

      cntRound++;
    }

    ss << "RESULT\n";
    if (pFirst == first->size() && pSecond == second->size())
      ss << "DRAW\n";
    else {
      int p = 0;

      if (pFirst != first->size()) {
        p = pFirst;
        wonArmy = first;
      } else {
        p = pSecond;
        wonArmy = second;
      }

      ss << wonArmy->getName() << " Win\n";
      ss << wonArmy->getGeneral()->toString() << "\n";
      for (; p < wonArmy->size() - 1; p++)
        ss << wonArmy->getSoldier()[p]->toString() << "\n";
    }

    os << ss.str();
  }

  Soldier *whoWins(Soldier *a, Soldier *b) {

    bool aWinB = a->beats(*b);
    bool bWina = b->beats(*a);

    if (aWinB ^ bWina)
      return (aWinB) ? a : b;

    if (a->getStrength() > b->getStrength())
      return a;
    if (b->getStrength() > a->getStrength())
      return b;

    return nullptr;
  }
};

int main() {

  const char *inFile = "input.txt";
  const char *outFile = "output.txt";

  fstream f(inFile, ios::in);

  Army *first = new Army();
  first->read(f);
  // first->print(cout);

  Army *second = new Army();
  second->read(f);
  // second->print(cout);

  f.close();
  f.open(outFile, ios::out);

  Battle *bt = new Battle(first, second);
  bt->run(f);

  return 0;
}
