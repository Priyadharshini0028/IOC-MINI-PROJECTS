#include <stdio.h>
#include <stdlib.h>
#include <limits.h>
....................................................

struct Process {
    int pid, at, bt, pr;
    int ct, wt, tt;
    int remaining_bt;
};

void printResults(struct Process p[], int n) {
    float totalWT = 0, totalTT = 0;
    printf("\nPID\tAT\tBT\tCT\tWT\tTT\n");
    for (int i = 0; i < n; i++) {
        printf("P%d\t%d\t%d\t%d\t%d\t%d\n",
               p[i].pid, p[i].at, p[i].bt, p[i].ct, p[i].wt, p[i].tt);
        totalWT += p[i].wt;
        totalTT += p[i].tt;
    }
    printf("\nAverage Waiting Time = %.2f", totalWT / n);
    printf("\nAverage Turnaround Time = %.2f\n", totalTT / n);
}

//---------------- FCFS ----------------//
void fcfs(struct Process p[], int n) {
    int time = 0;
    for (int i = 0; i < n - 1; i++)
        for (int j = i + 1; j < n; j++)
            if (p[i].at > p[j].at) {
                struct Process temp = p[i];
                p[i] = p[j];
                p[j] = temp;
            }

    for (int i = 0; i < n; i++) {
        if (time < p[i].at)
            time = p[i].at;
        time += p[i].bt;
        p[i].ct = time;
        p[i].tt = p[i].ct - p[i].at;
        p[i].wt = p[i].tt - p[i].bt;
    }
    printResults(p, n);
}

//---------------- SJF Non-Preemptive ----------------//
void sjf_non(struct Process p[], int n) {
    int time = 0, completed = 0;
    int done[50] = {0};

    while (completed < n) {
        int idx = -1, minBT = INT_MAX;
        for (int i = 0; i < n; i++) {
            if (!done[i] && p[i].at <= time && p[i].bt < minBT) {
                minBT = p[i].bt;
                idx = i;
            }
        }
        if (idx == -1) { time++; continue; }
        time += p[idx].bt;
        p[idx].ct = time;
        p[idx].tt = p[idx].ct - p[idx].at;
        p[idx].wt = p[idx].tt - p[idx].bt;
        done[idx] = 1;
        completed++;
    }
    printResults(p, n);
}

//---------------- SJF Preemptive ----------------//
void sjf_pre(struct Process p[], int n) {
    int time = 0, completed = 0;
    int done[50] = {0};
    for (int i = 0; i < n; i++)
        p[i].remaining_bt = p[i].bt;

    while (completed < n) {
        int idx = -1, minBT = INT_MAX;
        for (int i = 0; i < n; i++) {
            if (!done[i] && p[i].at <= time && p[i].remaining_bt < minBT && p[i].remaining_bt > 0) {
                minBT = p[i].remaining_bt;
                idx = i;
            }
        }
        if (idx == -1) { time++; continue; }
        p[idx].remaining_bt--;
        time++;
        if (p[idx].remaining_bt == 0) {
            p[idx].ct = time;
            p[idx].tt = p[idx].ct - p[idx].at;
            p[idx].wt = p[idx].tt - p[idx].bt;
            done[idx] = 1;
            completed++;
        }
    }
    printResults(p, n);
}

//---------------- Priority Non-Preemptive ----------------//
void priority_non(struct Process p[], int n) {
    int time = 0, completed = 0;
    int done[50] = {0};

    while (completed < n) {
        int idx = -1, highest = INT_MAX;
        for (int i = 0; i < n; i++) {
            if (!done[i] && p[i].at <= time && p[i].pr < highest) {
                highest = p[i].pr;
                idx = i;
            }
        }
        if (idx == -1) { time++; continue; }
        time += p[idx].bt;
        p[idx].ct = time;
        p[idx].tt = p[idx].ct - p[idx].at;
        p[idx].wt = p[idx].tt - p[idx].bt;
        done[idx] = 1;
        completed++;
    }
    printResults(p, n);
}

//---------------- Priority Preemptive ----------------//
void priority_pre(struct Process p[], int n) {
    int time = 0, completed = 0;
    int done[50] = {0};
    for (int i = 0; i < n; i++)
        p[i].remaining_bt = p[i].bt;

    while (completed < n) {
        int idx = -1, highest = INT_MAX;
        for (int i = 0; i < n; i++) {
            if(!done[i] && p[i].at <= time && p[i].pr < highest && p[i].remaining_bt > 0) {
                highest = p[i].pr;
                idx = i;
            }
        }
        if (idx == -1) { time++; continue; }
        p[idx].remaining_bt--;
        time++;
        if (p[idx].remaining_bt == 0) {
            p[idx].ct = time;
            p[idx].tt = p[idx].ct - p[idx].at;
            p[idx].wt = p[idx].tt - p[idx].bt;
            done[idx] = 1;
            completed++;
        }
    }
    printResults(p, n);
}

//---------------- Round Robin ----------------//
void round_robin(struct Process p[], int n, int quantum) {
    int time = 0, completed = 0;
    int inQueue[50] = {0};
    int queue[1000], front = 0, rear = 0;

    for (int i = 0; i < n; i++)
        p[i].remaining_bt = p[i].bt;

    // sort by arrival time
    for (int i = 0; i < n - 1; i++)
        for (int j = i + 1; j < n; j++)
            if (p[i].at > p[j].at) {
                struct Process temp = p[i];
                p[i] = p[j];
                p[j] = temp;
            }

    time = p[0].at;
    queue[rear++] = 0;
    inQueue[0] = 1;

    while (completed < n) {
        if (front == rear) {
            for (int i = 0; i < n; i++)
                if (p[i].remaining_bt > 0) {
                    time = p[i].at;
                    queue[rear++] = i;
                    inQueue[i] = 1;
                    break;
                }
        }

        int idx = queue[front++];
        inQueue[idx] = 0;

        int exec = (p[idx].remaining_bt > quantum) ? quantum : p[idx].remaining_bt;
        p[idx].remaining_bt -= exec;
        time += exec;

        for (int i = 0; i < n; i++) {
            if (!inQueue[i] && p[i].remaining_bt > 0 && p[i].at <= time) {
                queue[rear++] = i;
                inQueue[i] = 1;
            }
        }

        if (p[idx].remaining_bt == 0) {
            p[idx].ct = time;
            p[idx].tt = p[idx].ct - p[idx].at;
            p[idx].wt = p[idx].tt - p[idx].bt;
            completed++;
        } else {
            queue[rear++] = idx;
            inQueue[idx] = 1;
        }
    }

    printResults(p, n);
}

//---------------- Main ----------------//
int main() {
    int n;
    printf("Enter number of processes: ");
    scanf("%d", &n);
    struct Process p[50];

    for (int i = 0; i < n; i++) {
        p[i].pid = i + 1;
        printf("\nEnter AT, BT, Priority for P%d: ", i + 1);
        scanf("%d %d %d", &p[i].at, &p[i].bt, &p[i].pr);
    }

    printf("\nSelect Algorithm:\n");
    printf("1. FCFS\n2. SJF Non-Preemptive\n3. SJF Preemptive\n4. Priority Non-Preemptive\n5. Priority Preemptive\n6. Round Robin\n");
    int ch;
    scanf("%d", &ch);

    switch (ch) {
        case 1: fcfs(p, n); break;
        case 2: sjf_non(p, n); break;
        case 3: sjf_pre(p, n); break;
        case 4: priority_non(p, n); break;
        case 5: priority_pre(p, n); break;
        case 6: {
            int q;
            printf("Enter Time Quantum: ");
            scanf("%d", &q);
            round_robin(p, n, q);
            break;
        }
        default: printf("Invalid choice!\n"); break;
    }

    return 0;
}