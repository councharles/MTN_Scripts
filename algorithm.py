class Node:
    def __init__(self, data=None):
        self.data = data
        self.ref = None

class linklist:
    def __init__(self):
        self.head=Node()

    def append(self,data):
        new_node=Node(data)
        pre=self.head
        while (pre.ref is not None):
            pre = pre.ref
        pre.ref=new_node

    def header(self, data):
        node= Node(data)
        node.ref=self.head
        self.head=node

    def insertNode(self,data,index=0):
        node = Node(data)
        pre = self.head
        i = 1
        while pre.ref is not None and i != index:
            i+=1
            pre=pre.ref
        if i < index:
            print("Out of Index, cant insert "+str(data)+ " at the position")
            return
        node.ref=pre.ref
        pre.ref=node

    def printn(self):
        if self.head is None:
            print("list is Empty")
            return
        pre =self.head
        while pre.ref is not None:
            pre=pre.ref
            print(pre.data)


def gg(g):
    if g < 2: return
    p=g/2
    print(p)
    gg(p)
    print(3+p)
gg(100)

def zz(a):
    j=0
    for s in a:
        j+=s
    print(j)
zz([1,5,6,7])

def rs(ar):
    if ar<=1:return ar
    return ar * rs(ar-1)
print(rs(7))


def ms(aa):
    if (len(aa))<=1: return aa
    r = aa[:len(aa)//2]
    l = aa[len(aa) // 2:]
    ms(r)
    ms(l)
    sm(r,l,aa)
def sm(a,b, aa):
    i= j= k = 0
    while i < len(a) and j < len(b):
        if (a[i]<b[j]):
            aa[k]=a[i]
            i+=1
            k+=1
        else:
            aa[k]=b[j]
            j+=1
            k+=1
    while i < len(a) :
            aa[k]=a[i]
            i+=1
            k+=1
    while j < len(b):
            aa[k]=b[j]
            j+=1
            k+=1

ww =[66,3,4,5,2,7,9,10,77,67,30,89]
ms(ww)
print(ww)

def qs(aa,p,r,l):
    p=aa[0]

def binary_search(arr, s):
    arr.sort()
    if (len(arr)<=1): return
    mid = (len(arr))//2
    if arr[mid]==s:return mid
    if arr[mid]<s:
        binary_search(arr[mid+1:],s) # right side search
    else:
        binary_search(arr[:mid-1],s) # left side search

print(binary_search([3,5,8,4,9,7], 4))


aa = linklist()
aa.append(11)
aa.append(10)
aa.append(10)
aa.insertNode(10,5)
#aa.header(8)
aa.printn()
