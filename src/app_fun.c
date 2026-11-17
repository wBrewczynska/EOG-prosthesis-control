/*
	Sample application interoperating with Neurobit device.

	Application & platform specific functions
	called back by protocol state machine.
	
	Source code for Microsoft Windows, as an example.

	Copyright (c) by Neurobit Systems, 2010-2022

--------------------------------------------------------------------------*/

#include "common.h"
#include "api.h"
#include "app_fun.h"

#include <stdio.h>

/* Number of a sample value characters in output file */
#define FLOAT_WIDTH 9

/* Display message for an user */
void NdUserMsg(word dc, const char *msg)
{
	fprintf(stderr, "U(%i) %s\n", dc, msg);
	fprintf(stderr, "\n");
}

/* Update specified indicator of measurement state at the level of user interface.
	data argument pass additional information specific to a given indicator. */
void NdUserInd(word dc, int ind, word data)
{
	/* Artifact info */
	static const char* const art_msgs[ND_SIG_LOSS+1] = {
		"Signal OK",
		"No signal",
		"Signal OVERRANGE",
		"Processor OVERLOAD. Sample loss might occur."
	};

	fprintf(stderr, "I(%i) ", dc);
	switch (ind) {
	case ND_IND_LINK:
		switch (data) {
		case ND_LINK_CON:
			fprintf(stderr, "LINK: Link CONNECTED\n");
			break;
		case ND_LINK_DISC:
			fprintf(stderr, "LINK: Link DISCONNECTED\n");
			break;
		case ND_LINK_ERR:
			fprintf(stderr, "LINK: Communication ERROR\n");
			break;
		}
		break;

	case ND_IND_BAT:
		switch (data) {
		case ND_BAT_FRESH:
		case ND_BAT_OK:
			fprintf(stderr, "BAT: Battery OK\n");
			break;
		case ND_BAT_WEAK:
			fprintf(stderr, "BAT: Battery weak\n");
			break;
		case ND_BAT_FLAT:
			fprintf(stderr, "BAT: Battery FLAT\n");
			break;
		}
		break;

	case ND_IND_SIGNAL:
		if (data & 0xff00)
			/* Signal state in normal channel */
			fprintf(stderr, "SIG(%s): %s\n", DevInfo.names[(data >> 8) - 1], art_msgs[data & 0x00ff]);
		else
			/* Sum signal state */
			fprintf(stderr, "SIG(SUM): %s\n", art_msgs[data]);
		break;

	case ND_IND_PAUSE:
		fprintf(stderr, "PAUSE: %s\n", data ? "on" : "off");
		break;
	}
}

/*odbior probek od sterownika*/
void NdProcSamples(word dc, word phase, word sum_st, const NdPackChan* chans)
{
	const NdPackChan *a = &chans[0];   /*wskaznik na dane kanalu A*/
	const NdPackChan *b = &chans[1];  /*wskaznikna dane kanalu B */
	int n,j;

	if (a->samps == NULL || b->samps == NULL)
		return;   /* kanal A lub B wylaczony - nic nie wypisuj */
    
	n = (a->num < b->num) ? a->num : b->num; 
	for (j = 0; j < n; j++) {
		printf("%g\t%g\n",
			a->samps[j] * DevInfo.coeff[0],            /*przelicznaie na uV*/
			b->samps[j] * DevInfo.coeff[1]);
	}
	fflush(stdout);   /*tekst do potoku dla Python*/
}

// #ifndef SYNC_SAMPLES_INLINE
// /*** Easier version: 
// 	samples received in each data packet are listed channel by channel 
// 	(on line per channel). ***/

// /* Process received samples */
// void NdProcSamples(word dc, word phase, word sum_st, const NdPackChan* chans)
// {
// 	int i, j;
// 	const NdPackChan* ch;

// #ifdef STATUS_INFO
// 	/* Print common voltage state in the 1st line */
// 	printf("[%i]\n", sum_st);
// #endif
// 	/* Loop by channels */
// 	for (i = 0, ch=chans; i < DevInfo.dev_chans; i++, ch++) {
// 		if (ch->num == 0)
// 			/* No samples in the channel at the moment */
// 			continue;
// 		const NdPackSample *s;
// 		printf("%s", DevInfo.names[i]);
// 		/* Loop by samples */
// 		for (j = 0, s = ch->samps; j < ch->num; j++, s++) {
// 			printf("\t%-*g", FLOAT_WIDTH, *s * DevInfo.coeff[i]);
// 		}
// #ifdef STATUS_INFO
// 		/* Print channel signal status */
// 		printf("\t[%i]", ch->sig_st);
// #endif
// 		printf("\n");
// 	}
// }

// #else /* defined(SYNC_SAMPLES_INLINE) */
// /*** More complex version: 
// 	samples taken simultaneously in several channels are shown in the same 
// 	line, even if sample rates in individual channels are different
// 	(one line per the shortest sampling period).	***/

// /* Process received samples */
// void NdProcSamples(word dc, word phase, word sum_st, const NdPackChan *chans)
// {
// 	/* Example: Print received samples on console screen. */
// 	/* REMARK! Fast console output may significantly burden processor and
// 		limit effective data link throughput. In order to avoid link failure
// 		states use this example only with low sample rates, with small console
// 		window or with stdout redirected to disk file. */

// 	/* For simplification:
// 		* Continuous time is assumed (phase is not checked).
// 	*/

// 	char s[(MAX_SIGNALS * (FLOAT_WIDTH+1) + 2) + 1];
// 	char *p = s;
// 	word endphase = 0;  /* Flag of the last phase in input sample packet */
// 	word snum[MAX_SIGNALS]; /* Array of indexes of current samples from individual channels */
// #ifdef STATUS_INFO
// 	short statuses[MAX_SIGNALS]; /* Vector of current signal statuses for individual channels */
// #endif

// 	memset(snum, 0, sizeof(snum));
// 	/* Loop by sampling phases */
// 	do {
// 		word i, *n;
// 		const NdPackChan *ch;
		
// 		/* Loop by channels */
// 		for (i=0, ch=chans, n=snum; i<DevInfo.dev_chans; i++, ch++, n++) {
// 			if (!ch->samps)
// 				/* Channel disabled */
// 				continue;
// 			if ((phase+1)&ch->mask) {
// 				/* Channel was not sampled at current phase */
// 				p += sprintf(p, "\t");
// 				continue;
// 			}
// 			/* There is a sample from this channel in current phase. */
// 			p += sprintf(p, "\t%-*g", FLOAT_WIDTH, ch->samps[*n] * DevInfo.coeff[i]);
// #ifdef STATUS_INFO
// 			statuses[i] = ch->sig_st;  /* Update status for channel "i" */
// #endif

// 			(*n)++;
// 			if (*n==ch->num)
// 				endphase = 1;
// 		}
// 		/* Output sample values for given sampling phase */
// 		printf(s);
// 		p = s;

// #ifdef STATUS_INFO
// 		printf("\t[%i", sum_st);
// 		for (i=0, ch=chans; i<DevInfo.dev_chans; i++, ch++) {
// 			if (!ch->samps)
// 				/* Channel disabled */
// 				continue;
// 		  printf("%i", statuses[i]);
// 		}
// 		printf("]");
// #endif /* STATUS_INFO */
// 		printf("\n");

// 		phase++;
// 	} while (!endphase);
// }
// #endif /* defined(SYNC_SAMPLES_INLINE) */
