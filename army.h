#ifndef _ARMY_H
#define _ARMY_H

#include "soldier.h"
#include <cstddef>
#include <cstdio>
#include <cstring>
#include <iostream>
#include <sstream>
#include <string>
#include <vector>

#define NULL_TERMINATOR '\0'

const char *delim = " \n";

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

  // void readSoldierStats(const char *buff, string &code, double &attack,
  //                       double &defense, bool &equipped, int &strength,
  //                       double &experience)

  // {
  //   char t[LEN];
  //   char *seg;
  //   strcpy(t, buff);

  //   seg = strtok(t, delim);
  //   seg = (strtok(NULL, delim));
  //   if (seg)
  //     code = string(seg);
  //   else
  //     code = "";
  //   attack = stof(strtok(NULL, delim));
  //   defense = stof(strtok(NULL, delim));
  //   equipped = (strcmp(strtok(NULL, delim), "YES") == 0) ? true : false;
  //   strength = stoi(strtok(NULL, delim));
  //   seg = strtok(NULL, delim);

  //   if (strcmp(seg, generalType) == 0) {
  //     experience = stof(seg);
  //   }

  //     // allocate objects in this class
  // }
  // read instead of rule of the big three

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

    Soldier *teamA, *teamB, *winner;
    Army *wonArmy;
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

        // If A wins then we must push the next soldier in B up
        // Not A!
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

#endif
