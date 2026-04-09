from array import array


class OperationCounter:
    def __init__(self):
        self.recursive_calls = 0
        self.comparisons = 0
        self.swaps = 0

    def total_operations(self): #сортировка
        return self.recursive_calls + self.comparisons + self.swaps


def stooge_sort(sequence, left=0, right=None, counter=None):
    if counter is None:
        counter = OperationCounter()

    if right is None:
        right = len(sequence) - 1
    counter.recursive_calls += 1

    # Если диапазон пустой или из одного элемента — уже отсортирован
    if left >= right:
        return counter

    #сравнение крайние элементы
    counter.comparisons += 1
    if sequence[left] > sequence[right]:
        sequence[left], sequence[right] = sequence[right], sequence[left]
        counter.swaps += 1

    #если элементов больше двух, рекурсивно сортируем части
    if right - left + 1 > 2:
        third = (right - left + 1) // 3

        # Первая 2/3 части
        stooge_sort(sequence, left, right - third, counter)

        # Последняя 2/3 части
        stooge_sort(sequence, left + third, right, counter)

        # Снова первая 2/3 части
        stooge_sort(sequence, left, right - third, counter)

    return counter


def make_list_copy(data): #создаем копию в лист
    return list(data)


def make_array_copy(data): #копия array
    return array("i", data)