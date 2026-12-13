#ifndef _SOLDIER_H
#define _SOLDIER_H

#include <cstdio>
#include <iomanip>
#include <iostream>
#include <sstream>
#include <string>

#define LEN 301

using namespace std;

// MSSV : 25120405

const char generalType[] = "AG";
const char types[] = "VAK";
const int v = 2;     // scale up valiant's defense
const float a = 1.5; // scale up archer's attack
const int k = 3;     // scale up both stats. for knight

const float h[] = {.5, 1, 1.5, 2}; // factor of general's experience
const int p = 30; // number of points decreased after every won battles

// TESTING VALUES !

// const int v = 2;     // scale up valiant's defense
// const float a = 2.5; // scale up archer's attack
// const int k = 2;     // scale up both stats. for knight

// const float h[] = {.5, 1, 2, 2.5}; // factor of general's experience
// const int p = 15; // number of points decreased after every won battles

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

  // types : V, A, K, AG
  virtual string typeCode() const = 0;

  // combined with equipments
  virtual double attackFactor() const = 0;
  virtual double defenseFactor() const = 0;

  // calculate actual combat capability
  // check this function correctness?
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

  // add experince at the end
  string toString() const override {
    stringstream ss;

    // ss << typeCode() << " " << getCode() << " " << fixed << setprecision(2)
    //    << attack << " " << defense << " " << isEquipped() << " " << strength
    //    << " " << experience;
    //
    ss << Soldier::toString() << " " << fixed << setprecision(2) << experience;

    return ss.str();
  }
};

#endif
