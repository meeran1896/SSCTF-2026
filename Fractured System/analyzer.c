#include <stdio.h>
#include <stdlib.h>

void analyze(char *file){

    char buf[256];
    FILE *f;

    f = fopen(file,"r");

    if(!f){
        printf("Cannot open file\n");
        return;
    }

    fgets(buf,sizeof(buf),f);

    printf("Running analyzer...\n");

    // VULNERABILITY
    system(buf);

    fclose(f);
}

int main(int argc,char *argv[]){

    if(argc < 2){
        printf("Usage: analyzer <file>\n");
        return 0;
    }

    analyze(argv[1]);

    return 0;
}
