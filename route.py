class StationStop:
    """One stop; repeated codes must still have different node identities."""
    def __init__(self, code, name, line):
        self.code = code
        self.name = name
        self.line = line
        self.prev = None
        self.next = None

    def __str__(self):
        return f"[{self.code}: {self.name}]"



        


class UndoStack:
    """Implement your own LIFO abstraction. A list backing store is allowed.
    Store compact edit records, never whole-route snapshots.
    You may add your own record class(es) or use tuples/dictionaries.
    """
    def __init__(self):
        self.records = []


    def push(self, record):
        self.records.append(record)
    def pop(self):
        if self.records==[]:
            return None
        else:
            return self.records.pop()

    def is_empty(self):
        return len(self.records) == 0


class ServiceRoute:
    """Implement a doubly linked list and identity-preserving undo.
    Expose head and tail (None when empty). No list may store live node order.
    For all anchor arguments, None means the virtual position before head.
    Validate every edit fully before changing any link or history record.
    """
    def __init__(self, station_table, initial_codes=None):

        self.station_table = station_table
        self.head = None
        self.tail = None
        self._length = 0
        self.history = UndoStack()


        if initial_codes is None:
            initial_codes = []

        for code in initial_codes:
             if type(code) != str:
                raise ValueError(f"Invalid station code: {code}")
             if code not in self.station_table:
                raise ValueError(f"Unknown station code: {code}")
             

                
        for code in initial_codes:
            if self.head is None:
                self.head = StationStop(code, *self.station_table[code])
                self.tail = self.head
            else:
                new_stop = StationStop(code, *self.station_table[code])
                
                self.tail.next=new_stop
                new_stop.prev=self.tail
                self.tail=new_stop

            self._length+=1


    def search_first(self, code):
        current =self.head
        while current is not None:
            if current.code==code:
                return current
            else:
                current =current.next
        return None

    def insert_after(self, anchor, code):

        current = self.head
        if type(code) != str or code not in self.station_table:
            return False

    
        if anchor != None:
            while current is not None:
                if current is anchor:
                    break
                else:
                    current = current.next
            if current is None:
                return False

        new_stop =StationStop(code, *self.station_table[code])
        if anchor is None: # insert at head
            successor = self.head 
            new_stop.next = successor
            self.head = new_stop
            if successor is not None: 
                successor.prev = new_stop 
            if successor is None: # insert into empty route
                self.tail = new_stop
        else: #insert after anchor
            successor = anchor.next
            new_stop.next = successor
            if successor is not None: # insert in middle
                successor.prev= new_stop
            anchor.next = new_stop
            new_stop.prev = anchor
            if successor is None: # insert at tail
                self.tail = new_stop


        self._length+=1
        self.history.push(('insert', anchor, new_stop))
        return True

    def delete_after(self, anchor):
        if type(anchor) != StationStop and anchor is not None:
            return False
        
        if anchor is not None: #check if anchor in route
            current = self.head
            while current is not None:
                if current is anchor:
                    break
                else:
                    current = current.next
            if current is None:
                return False 
              
        else: #anchor is None, check if head exists
            if self.head is None:
                return False
            
        if anchor is None:
            target =self.head
        else:
            target =anchor.next 
        if target is None:
            return False
        
        
        successor = target.next
        if anchor is not None:
            anchor.next = target.next  
        if target.next is not None:
            successor.prev = anchor
        if anchor is None: #target is head
            self.head = target.next
        if successor is None: #target is tail
            self.tail = anchor

        self._length-=1
        target.next = None
        target.prev = None
        self.history.push(('delete', anchor, target, successor))
        return True 


    def replace_after(self, anchor, code):

        if type(code) != str or code not in self.station_table:
            return False
        if type(anchor) != StationStop and anchor is not None:
            return False

       
        if anchor is not None: #check if anchor in route
            current = self.head
            target = anchor.next
            while current is not None:
                if current is anchor:
                    break
                else:
                    current = current.next
            if current is None:
                return False 
            if anchor.next is None: #anchor is tail, no target
                return False
        else: #anchor is None, check if head exists
            target = self.head
            if target is None:
                return False
        if target.code == code: #same code
            return False

        old_code = target.code
        old_name = target.name
        old_line = target.line #saved for undo
        target.code = code
        target.name, target.line = self.station_table[code]
        self.history.push(('replace', anchor, target, old_code, old_name, old_line))
        return True
        

    def move_block_after(self, source_prev, length, destination):


        current = self.head
        if source_prev is None:
            source_found = True
        else:
            source_found = False
        if destination is None:
            destination_found = True
        else:
            destination_found = False
        while current is not None:
            if current is source_prev:
                source_found = True
            if current is destination:
                destination_found = True
            current = current.next
        if not source_found or not destination_found:
            return False

        
        if type(length)!=int or length<1:
            return False
        
        if source_prev is not None and not isinstance(source_prev, StationStop):
            return False
        if destination is not None and not isinstance(destination, StationStop):
            return False

        if destination is source_prev:
            return False
        
        if source_prev is None:
            first = self.head
        else:
            first = source_prev.next

        if first is None:
            return False

        current = first
        last = first
        for i in range(length - 1):
            current = current.next
            if current is None:
                return False
            last = current

        current = first
        for i in range(length):
            if current is destination:
                return False
            current = current.next

        source_next = last.next #store for undo
        if source_prev is None: #if block is at head  
            self.head = last.next
        else:
            source_prev.next = last.next
        if last.next is not None:
            last.next.prev = source_prev
        else: #if block is at tail
            self.tail = source_prev        
        if destination is None: #insert at head
            first.prev = None
            last.next = self.head
            if self.head is not None:
                self.head.prev = last
            self.head = first
            if self.tail is None: #if route was empty before move
                self.tail = last
        else: #insert after destination
            first.prev = destination
            last.next = destination.next
            if destination.next is not None:
                destination.next.prev = last
            destination.next = first
            if last.next is None: #if block inserted at tail
                self.tail = last
        self.history.push(('move', source_prev, first, last, destination, source_next))
        return True

    def undo(self):
        record = self.history.pop()  # pop last record after undo
        if record is None:
            return False

        if record[0] == 'insert':
            anchor = record[1]
            new_stop = record[2]      
            successor = new_stop.next
            if anchor is not None:
                anchor.next = new_stop.next  
            if new_stop.next is not None:
                successor.prev = anchor
            if anchor is None: #target is head
                self.head = new_stop.next
            if successor is None: #target is tail
                self.tail = anchor
            self._length-=1
            new_stop.next = None
            new_stop.prev = None

        if record[0] == 'replace':
            target = record[2]
            target.code = record[3]
            target.name = record[4]
            target.line = record[5]

        if record[0] == 'delete':
            anchor = record[1]
            target = record[2]
            successor = record[3]
            if anchor is None: # insert at head
                target.prev = None
                target.next = successor
                self.head = target
                if successor is None: # insert into empty route
                    self.tail = target
            else: #insert after anchor
                anchor.next = target
                target.prev = anchor
                target.next = successor
            if successor is not None: # insert in middle
                successor.prev= target
            if successor is None: # insert at tail
                self.tail = target
            self._length+=1

        if record[0] == 'move':
            source_prev = record[1]
            first = record[2]
            last = record[3]
            destination = record[4]
            source_next = record[5]
            current_prev = first.prev
            current_next = last.next
            if current_prev is None: #if block is at head  
                        self.head = current_next
            else:
                current_prev.next = current_next
            if current_next is not None:
                current_next.prev = current_prev
            else: #if block is at tail
                self.tail = current_prev
            if source_prev is None: #insert at head
                first.prev = None
                last.next=source_next
                if self.head is not None:
                    self.head.prev = last
                self.head = first
                if source_next is None: #if route was empty before move
                    self.tail = last
            else: #insert after destination
                source_prev.next = first
                first.prev = source_prev
                last.next = source_next
                if source_next is not None:
                    source_next.prev = last
                if last.next is None: #if block inserted at tail
                    self.tail = last

        return True
    def __len__(self):
        return self._length
    def __str__(self):
        if self.head==None:
            return '(empty)'
        stops=[]
        current=self.head
        while current is not None:
            stops.append(str(current))
            current=current.next
        return ' <-> '.join(stops)
    def to_reverse_string(self):
        if self.tail==None:
            return '(empty)'
        stops=[]
        current=self.tail
        while current is not None:
            stops.append(str(current))
            current=current.prev
        return ' <-> '.join(stops)

if __name__ == "__main__":
    table = {"A": ("Park", "East"), "B": ("Quay", "East"), "C": ("Hill", "East")}
    route = ServiceRoute(table, ["A", "B", "A"])
    start, end = route.head, route.tail
    print(route)
    route.insert_after(start, "C")
    print(route)
    print(route.to_reverse_string())
    assert len(route) == 4
    route.undo()
    assert len(route) == 3 and route.head is start and route.tail is end
    print(route)
