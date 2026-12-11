#ifndef _ARMY_H
#define _ARMY_H

#include "soldier.h"
#include <istream>
#include <ostream>
#include <vector>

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

  // read instead of rule of the big three
  void read(istream &is) {}
  void print(ostream &os) {}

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
