#include "army.h"
#include "soldier.h"
#include <fstream>
#include <iostream>

int main() {

  const char *inFile = "in.i";
  const char *outFile = "out.i";

  ifstream f(inFile, ios::in);

  Army *first = new Army();
  first->read(f);
  first->print(cout);

  Army *second = new Army();
  second->read(f);
  second->print(cout);

  return 0;
}
