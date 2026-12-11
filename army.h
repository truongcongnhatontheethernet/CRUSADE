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
    soldiers.resize(0);
  };
  ~Army() {
    delete general;
    for (auto i : soldiers)
      delete i;
  }

  void readSoldierStats(const char *buff, string &code, double &attack,
                        double &defense, bool &equipped, int &strength)

  {
    char t[LEN];
    char *seg;
    strcpy(t, buff);

    seg = (strtok(t, delim));
    if (seg)
      code = string(seg);
    else
      code = "";
    attack = stof(strtok(NULL, delim));
    defense = stof(strtok(NULL, delim));
    equipped = (strcmp(strtok(NULL, delim), "YES") == 0) ? true : false;
    strength = stoi(strtok(NULL, delim));
  }
  // read instead of rule of the big three
  void read(istream &is) {
    Soldier *newRecruit = nullptr;

    char buff[LEN];
    char *pN = nullptr;
    int n = 0;
    string code;
    double attack;
    double defense;
    bool equipped;
    int strength;

    if (is.getline(buff, LEN, '\n')) {

      cout << buff;

      pN = buff + strlen(buff);
      while (*pN != ' ')
        pN--;

      *pN = NULL_TERMINATOR;
      name = string(buff);

      pN++;
      n = stoi(pN);
    }
    // read general's info
    if (is.getline(buff, LEN, '\n')) {
      double experience;
      strtok(buff, delim);
      readSoldierStats(buff, code, attack, defense, equipped, strength);
      experience = stof(strtok(NULL, delim));

      general =
          new General(code, attack, defense, equipped, strength, experience);
    }

    n--;
    while (n--) {
      is.getline(buff, LEN, '\n');
      newRecruit = nullptr;
      char t[LEN];
      char type;
      strcpy(t, buff);
      type = *strtok(t, delim);

      readSoldierStats(buff, code, attack, defense, equipped, strength);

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

    for (int i = 0; i < size(); i++) {
      ss << soldiers[i]->toString();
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

  void run(ostream &os) {}
};

#endif
