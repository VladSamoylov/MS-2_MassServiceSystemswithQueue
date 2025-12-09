import simpy
import numpy as np
from collections import defaultdict

COLOR_ANSI_RED = '\033[31m'
COLOR_ANSI_GREEN = '\033[32m'
COLOR_ANSI_BLUE = '\033[34m'
COLOR_ANSI_YELLOW = '\033[33m'
COLOR_ANSI_FIOL = '\033[35m'
COLOR_ANSI_RESET = '\033[0m'

CategoryParams = {
    1: {'ARRIVEINTERVAL': 510, 'SERVICETIME': 300},
    2: {'ARRIVEINTERVAL': 420, 'SERVICETIME': 100}
}

CustomsCategoryParams = {
    1: {'ARRIVEINTERVAL': 200, 'SERVICETIME': 200},
    2: {'ARRIVEINTERVAL': 200, 'SERVICETIME': 150}
}

moneyLossesPerSec = 0.25
workDaySec = 8 * 3600

class WarehousePriority:
    def __init__(self, env):
        self.env = env
        self.storekeeper = simpy.PriorityResource(env, capacity = 1)
        self.waitTimes = defaultdict(list)
        self.queueLengths = []
        self.queueTimes = []
        self.totalCost = 0
        self.mechanicsServed = defaultdict(int)

    def MechanicProcess(self, mechanicId, category, CategoryParams):
        arriveTime = self.env.now
        print(f"{COLOR_ANSI_YELLOW}{arriveTime:>8.2f}{COLOR_ANSI_RESET}: Механік {COLOR_ANSI_BLUE}{mechanicId}{COLOR_ANSI_RESET} "
              f"({COLOR_ANSI_GREEN}{category}{COLOR_ANSI_RESET} категорії) прийшов на склад")
        
        priority = 0 if category == 2 else 1

        with self.storekeeper.request(priority=priority) as req:
            queueStart = self.env.now
            yield req
            waitTime = self.env.now - queueStart
            waitingCost = waitTime * moneyLossesPerSec
            self.totalCost += waitingCost

            print(f"{COLOR_ANSI_YELLOW}{self.env.now:>8.2f}{COLOR_ANSI_RESET}: Механік {COLOR_ANSI_BLUE}{mechanicId}{COLOR_ANSI_RESET} "
                f"({COLOR_ANSI_GREEN}{category}{COLOR_ANSI_RESET} категорії) почав обслуговування (очікував {COLOR_ANSI_RED}{waitTime:.1f}{COLOR_ANSI_RESET} сек, "
                f"збиток становить - {COLOR_ANSI_RED}{waitingCost:.2f}{COLOR_ANSI_RESET} г. о.)")
        
            serviceTime = CategoryParams[category]['SERVICETIME']
            yield self.env.timeout(serviceTime)

        print(f"{COLOR_ANSI_YELLOW}{self.env.now:>8.2f}{COLOR_ANSI_RESET}: Механік {COLOR_ANSI_BLUE}{mechanicId}{COLOR_ANSI_RESET} "
              f"({COLOR_ANSI_GREEN}{category}{COLOR_ANSI_RESET} категорії) отримав запчастину "
              f"(обслуговування {COLOR_ANSI_BLUE}{serviceTime}{COLOR_ANSI_RESET} сек)")
        self.waitTimes[category].append(waitTime)
        self.mechanicsServed[category] += 1

def CategoryGenerator(env, system, category, CategoryParams):
    mechanicId = 1
    while True:
        interval = CategoryParams[category]["ARRIVEINTERVAL"]
        yield env.timeout(interval)
        env.process(system.MechanicProcess(mechanicId, category, CategoryParams))
        mechanicId += 1

def QueueMonitor(env, system):
    while True:
        currentTime = env.now
        queueLength = len(system.storekeeper.queue)
        system.queueLengths.append(queueLength)
        system.queueTimes.append(currentTime)

        if currentTime % 600 < 1:
            print(f"{COLOR_ANSI_YELLOW}{currentTime:>8.2f}{COLOR_ANSI_RESET}: Черга {COLOR_ANSI_RED}{queueLength}{COLOR_ANSI_RESET} механіків")
            
        yield env.timeout(60)

def PriorityQueuesimulation():
    print(f"{COLOR_ANSI_FIOL}\n{'='*80}")
    print("МОДЕЛЮВАННЯ: Priority дисципліна обслуговування")
    print(f"\n{'='*80}{COLOR_ANSI_RESET}")

    env = simpy.Environment()
    system = WarehousePriority(env)

    env.process(CategoryGenerator(env, system, 2, CategoryParams))
    env.process(CategoryGenerator(env, system, 1, CategoryParams))
    env.process(QueueMonitor(env, system))

    env.run(until = workDaySec)

    print(f"{COLOR_ANSI_FIOL}\n{'='*80}")
    print("РЕЗУЛЬТАТИ МОДЕЛЮВАННЯ (Priority)")
    print(f"\n{'='*80}{COLOR_ANSI_RESET}")

    totalMechanics = sum(system.mechanicsServed.values())
    avgQueueLen = np.mean(system.queueLengths) if system.queueLengths else 0

    print(f"Загальна кількість обслужених механіків: {COLOR_ANSI_GREEN}{totalMechanics}{COLOR_ANSI_RESET}")
    print(f"З них категорії 1: {COLOR_ANSI_YELLOW}{system.mechanicsServed[1]}{COLOR_ANSI_RESET}")
    print(f"З них категорії 2: {COLOR_ANSI_YELLOW}{system.mechanicsServed[2]}{COLOR_ANSI_RESET}")
    print(f"Середня довжина черги: {COLOR_ANSI_RED}{avgQueueLen:.2f}{COLOR_ANSI_RESET} механіків")
    print(f"Загальні збитки від простою: {COLOR_ANSI_RED}{system.totalCost:.2f}{COLOR_ANSI_RESET} г.о.")
    print(f"Середній час очікування категорії 1: {COLOR_ANSI_YELLOW}{np.mean(system.waitTimes[1]):.1f}{COLOR_ANSI_RESET} сек")
    print(f"Середній час очікування категорії 2: {COLOR_ANSI_YELLOW}{np.mean(system.waitTimes[2]):.1f}{COLOR_ANSI_RESET} сек")

    return {
        'totalCost': system.totalCost,
        'avgQueueLen': avgQueueLen,
        'waitTimes': system.waitTimes,
        'mechanicsServed': system.mechanicsServed
    }

def CustomPriorityQueuesimulation():
    print(f"{COLOR_ANSI_FIOL}\n{'='*80}")
    print("МОДЕЛЮВАННЯ: Custom Priority дисципліна обслуговування")
    print(f"\n{'='*80}{COLOR_ANSI_RESET}")

    env = simpy.Environment()
    system = WarehousePriority(env)

    env.process(CategoryGenerator(env, system, 2, CustomsCategoryParams))
    env.process(CategoryGenerator(env, system, 1, CustomsCategoryParams))
    env.process(QueueMonitor(env, system))

    env.run(until = workDaySec)

    print(f"{COLOR_ANSI_FIOL}\n{'='*80}")
    print("РЕЗУЛЬТАТИ МОДЕЛЮВАННЯ (Custom Priority)")
    print(f"\n{'='*80}{COLOR_ANSI_RESET}")

    totalMechanics = sum(system.mechanicsServed.values())
    avgQueueLen = np.mean(system.queueLengths) if system.queueLengths else 0

    print(f"Загальна кількість обслужених механіків: {COLOR_ANSI_GREEN}{totalMechanics}{COLOR_ANSI_RESET}")
    print(f"З них категорії 1: {COLOR_ANSI_YELLOW}{system.mechanicsServed[1]}{COLOR_ANSI_RESET}")
    print(f"З них категорії 2: {COLOR_ANSI_YELLOW}{system.mechanicsServed[2]}{COLOR_ANSI_RESET}")
    print(f"Середня довжина черги: {COLOR_ANSI_RED}{avgQueueLen:.2f}{COLOR_ANSI_RESET} механіків")
    print(f"Загальні збитки від простою: {COLOR_ANSI_RED}{system.totalCost:.2f}{COLOR_ANSI_RESET} г.о.")
    print(f"Середній час очікування категорії 1: {COLOR_ANSI_YELLOW}{np.mean(system.waitTimes[1]):.1f}{COLOR_ANSI_RESET} сек")
    print(f"Середній час очікування категорії 2: {COLOR_ANSI_YELLOW}{np.mean(system.waitTimes[2]):.1f}{COLOR_ANSI_RESET} сек")

    return {
        'totalCost': system.totalCost,
        'avgQueueLen': avgQueueLen,
        'waitTimes': system.waitTimes,
        'mechanicsServed': system.mechanicsServed
    }

if __name__ == "__main__":
    print(f" {COLOR_ANSI_BLUE}Моделювання роботи складу з Priority дисципліною обслуговування{COLOR_ANSI_RESET}")
    print(f"Час моделювання: {COLOR_ANSI_YELLOW}{workDaySec/3600}{COLOR_ANSI_RESET} годин")
    resFIFO = PriorityQueuesimulation()

    print(f"{COLOR_ANSI_FIOL}\n{'='*80}{COLOR_ANSI_RESET}")

    print(f" {COLOR_ANSI_BLUE}Моделювання роботи складу з Custom Priority дисципліною обслуговування{COLOR_ANSI_RESET}")
    print(f"Час моделювання: {COLOR_ANSI_YELLOW}{workDaySec/3600}{COLOR_ANSI_RESET} годин")
    resFIFO = CustomPriorityQueuesimulation()
