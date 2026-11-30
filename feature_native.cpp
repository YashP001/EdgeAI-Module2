// Native arithmetic check; board timings must be measured separately on ESP32.
#include <stdio.h>
#include <stdlib.h>
#include <vector>
#ifndef M_PI
#define M_PI 3.14159265358979323846
#endif
#ifndef FEATURE_HEADER
#define FEATURE_HEADER "reference/features_fft_candidate.h"
#endif
#include FEATURE_HEADER

int main(int argc, char **argv) {
  if (argc != 10) return 2;
  FeatCfg c;
  c.fs=atoi(argv[1]); c.win=atoi(argv[2]); c.hop=atoi(argv[3]);
  c.nfft=atoi(argv[4]); c.mels=atoi(argv[5]); c.mfcc=atoi(argv[6]);
  FILE *input=fopen(argv[7], "rb"); if (!input) return 3;
  size_t count=(size_t)strtoul(argv[9], nullptr, 10);
  std::vector<float> samples(count);
  if (fread(samples.data(), sizeof(float), count, input)!=count) return 4;
  fclose(input);
  FeaturePipeline pipeline; if (!pipeline.begin(c)) return 5;
  FILE *output=fopen(argv[8], "wb"); if (!output) return 6;
  std::vector<float> values(pipeline.outSize());
  for (size_t first=0; first+c.win<=count; first+=c.hop) {
    pipeline.compute(samples.data()+first, values.data());
    if (fwrite(values.data(), sizeof(float), values.size(), output)!=values.size()) return 7;
  }
  fclose(output); return 0;
}
