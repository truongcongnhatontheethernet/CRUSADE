#include "army.h"
#include "soldier.h"
#include <fstream>
#include <iostream>

int main() {

  const char *inFile = "input.txt";
  const char *outFile = "output.txt";

  fstream f(inFile, ios::in);

  Army *first = new Army();
  first->read(f);
  first->print(cout);

  Army *second = new Army();
  second->read(f);
  second->print(cout);

  f.close();
  f.open(outFile, ios::out);

  Battle *bt = new Battle(first, second);
  bt->run(f);

  return 0;
}
