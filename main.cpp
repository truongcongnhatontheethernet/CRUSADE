#include "army.h"
#include "soldier.h"
#include <fstream>
#include <iostream>

int main() {

  const char *inFile = "in.i";
  const char *outFile = "in.i";

  ifstream f(inFile, ios::in);

  Army *first = new Army();
  first->read(f);
  first->print(cout);

  return 0;
}
