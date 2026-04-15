# --- ____________________________ --- #
# --- TEXT FILE INFORMATION IMPORT --- #
a=open('metro_data.txt')
mlss=[ word.strip() for word in a.readline().split('|')]
blss=[ word.strip() for word in a.readline().split('|')]
bblss=[ word.strip() for word in a.readline().split('|')]
ylss=[ word.strip() for word in a.readline().split('|')]
branch_stations=[ word.strip() for word in a.readline().split('|')]
data =[ [ word.strip() for word in line.split('|')] for line in a.readlines() ]
a.close()
rl=[]
for [ln, s, s1, s1t, itp] in data:
        if itp=='Y' : rl.append(s)
intersection_tuple=tuple(rl)

# --- _________________________ --- #
# --- DATABASE ACCESS FUNCTIONS --- #
def on_same_line(s1,s2): # are two st on same line?
        return any([(s1 in i) and (s2 in i) for i in (mlss,blss,bblss,ylss)])

def get_dict(ln): # get list corresponding list of a line
        return {'B':blss,'M':mlss,'BB':bblss,'Y':ylss}[ln]

def get_time_cons(st1,st2): # get time between consecutive stations
        if list in {type(st1),type(st2)}:
                if type(st1)==str:
                        if st1 in branch_stations:
                                return 0
                        return 5 # time for interchange
                else: return 0
        if st1==st2:
                if st1 in branch_stations:
                        return 0
                return 5 # time for interchange
        for [ln, s, s1, s1t, itp] in data:
                if (s==st1 and s1==st2) or (s1==st1 and s==st2):
                        return int(s1t)
        return None

def tell_line(st):# tell the line on which a station lies, based on priority
        for [ln, s, s1, s1t, itp] in data:
                if s==st.upper():
                        return ln
def is_int(st): # is the given st an intersection point?
        for [ln, s, s1, s1t, itp] in data:
                if s==st.upper():
                        if itp=='Y':
                                return True
                        else:
                                return False
                        
def get_idx(st,ln):# get position of st in the line list of ln
        dl=get_dict(ln)
        return dl.index(st.upper())

def get_direct(st1,st2,ln=False): # should we move left or right in line list to go from st1->st2
        # we find direction | -1 <- | +1 -> |
        if ln is False:
                for i in mlss,blss,bblss:
                        if (st1 in i) and (st2 in i):
                                dl=i
                                break
                else: print(st1,st2,'are on diff lines')
        else: dl=get_dict(ln)
        if dl.index(st1)<dl.index(st2): return 1
        else: return -1
        
def get_time_sl(st1,st2,ln):# get time between two non consecutive stations on same line
        if st1.upper()==st2.upper(): return 0
        d=get_direct(st1,st2,ln)
        ci=get_idx(st1,ln)
        ei=get_idx(st2,ln)
        dl=get_dict(ln)
        tm=0
        ni=ci+1
        while True:
                tm+=int(get_time_cons(dl[ci],dl[ci+d]))
                ci+=d
                if ci==ei:
                        break
        return tm

def get_time(st1,st2): # get time between any two staions on delhi metro lines
        ln1=tell_line(st1)
        ln2=tell_line(st2)
        if ln1==ln2: return get_time_sl(st1,st2,ln1)

        itps=get_itp()
        # lets check the time for each itp and find min time
        time,itp=min([(get_time_sl(st1,itp,ln1)+get_time_sl(itp,st2,ln2),itp) for itp in itps])
        
        return time

# --- ______________________ --- #
# --- TIME DISPLAY FUNCTIONS --- #
def rep(minutes): # represent in am|pm format
        h=minutes//60
        if h>12:
                h=h-12
                st=' PM'
        else:
                st=' AM'
        ms=str(minutes%60)
        if len(ms)==1:
                ms='0'+ms
        return(str(h)+':'+ms+st)

def un_rep(st): # tell no of minutes from am|pm format
        if ':' not in st:
                return False
        h,m=st.split(':')
        h=int(h)
        if 'm' in m.lower():
                m,s=m[:-2].strip(),m[-2:].strip()
                if s.upper()=='PM':
                        h+=12
                if len(m)==2 and m[0]=='0':
                        m=int(m[1])
                else:
                        m=int(m)
        else:
                m=int(m)
        t= h*60 +m
        if t<1440:
                return t
        else : return False

# --- ______________________________ --- #
# --- METRO TIME GENERATOR FUNCTIONS --- #
def get_metro_times(after,no_times,td=0):
        t=360
        ut=t+td
        base_times=[]
        while True:
                if ut>after:
                        base_times.append(ut)
                if (480 <= t < 600) or (1020 <= t < 1140):app=4
                else: app=8
                t+=app
                ut+=app
                if len(base_times)==no_times:
                        break
                if t>= 1380:
                        break
        return base_times
def tell_metro_time(st, dt, direction,no_times,after=360):
        if direction==1:
                path=dt[:dt.index(st)+1]
        else:
                path=dt[dt.index(st):]
        return get_metro_times(after,no_times,path_time(path))

# --- _______________________ --- #
# --- ROUTE FINDING FUNCTIONS --- #
def get_paths(ss,ds): # get possible paths from best available pathtype
        pls=[]
         # NO INTERCHANGE PATHS
        prime_paths=[]
        for i in mlss, blss, bblss,ylss:
                if ss in i:
                        pls.append(i)
                        if ds in i:
                                i1,i2=i.index(ss),i.index(ds)
                                if i1<i2:
                                        prime_paths.append([i]+[ i[j] for
                                        j in range(i1,i2+1)])
                                else:
                                        prime_paths.append([i]+[ i[j] for
                                        j in range(i1,i2-1,-1)])
        if prime_paths:
                return prime_paths
         # SINGLE INTERCHANGE PATHS
        favor_itps=[]
        for ipt in intersection_tuple:
                if on_same_line(ipt,ss) and on_same_line(ipt,ds):
                        favor_itps.append(ipt)
        if favor_itps:
                rl=[]
                for ipt in favor_itps:
                        for s1p in get_paths(ss,ipt):
                                for s2p in get_paths(ipt,ds):
                                        rl.append(s1p+s2p)
                return rl
        else:
        # BOTH INTERCHANGE ON SAME LINE
                sipts=[]
                dipts=[]
                for ipt in intersection_tuple :
                        if on_same_line(ipt,ss): sipts.append(ipt)
                        if on_same_line(ipt,ds): dipts.append(ipt)
                mid_itps=[]
                for sipt in sipts:
                        for dipt in dipts:
                                if on_same_line(dipt,sipt) :
                                        mid_itps.append((sipt,dipt))
                rl=[]
                for sipt,dipt in mid_itps :
                        for s1p in get_paths(ss,sipt):
                                for s2p in get_paths(sipt,dipt):
                                        for s3p in get_paths(dipt,ds):
                                                rl.append(s1p+s2p+s3p)
                return rl
def path_time(path): # get path time of a given path
        return sum([get_time_cons(path[i],path[i+1]) for i in range(len(path)-1)])

def find_best_path(s1,s2): # find best path for st1-> st2
        return min([(path_time(path), path) for path in get_paths(s1,s2)])


# --- _____________________________________ --- #
# --- USER EXPERIENCE ENHANCEMENT FUNCTIONS --- #

def printz(st='',ends='|',ml=70,fill=' ',al='l'): # constrain the data to a box and align accordingly
        if type(st)==tuple:
                a=len(max((st[0],st[2]),key=len))
                st=' '*(a-len(st[0]))+st[0]+' '+st[1]+' '+st[2]+' '*(a-len(st[2]))
        if st=='#':
                st=' '*(ml-4)
        rl=ml-len(st)-2*len(ends)-2
        if al=='c':
                rs=rl//2
                ls=rl-rs
                print(ends,fill,fill*ls,st,fill*rs,fill,ends,sep='')
        elif al=='r':
                print(ends,fill,fill*rl,st,fill,ends,sep='')
        else:
                print(ends,fill,st,fill*rl,fill,ends,sep='')
                
def print_path(path,end='|'): # print path in linear format
        for p in path:
                printz(' O IIT' if p=='IIT' else f' O {p.title()}',al='l',ends=end)
                printz(' |',al='l',ends=end)
                
# BONUS FUNCTIONS
def find_similarity(st1,st2,form='i**2'):# find how similar two strings are
        i=0
        t=0
        p=0
        for ss in '.,-':
                if ss in st1:
                        std=st1
                        st1=''
                        for i in std:
                                if i not in '.-,':
                                        st1+=i
                        break
        
        for ss in '.,-':
                if ss in st2:
                        std=st2
                        st2=''
                        for i in std:
                                if i not in '.-,':
                                        st2+=i
                        break
        for i in range(1,len(st2)+1):
                for j in range(len(st2)-i+1):
                        substr=st2[j:j+i]
                        for ss in '.,-':
                                if ss in substr:
                                        break
                        else:
                                if substr in st1:
                                        p+=eval(form)
                                t+=eval(form)
        st1,st2=st2,st1
        for i in range(1,len(st2)+1):
                for j in range(len(st2)-i+1):
                        substr=st2[j:j+i]
                        for ss in '.,-':
                                if ss in substr:
                                        break
                        else:
                                if substr in st1:
                                        p+=eval(form)
                                t+=eval(form)
        if t==0:
                return 0
        return (p*100)/t
def find_most_similar(mword,words): # find the word in words most similar to mword
        sword=[words[0]]
        sim=find_similarity(mword,sword[0])
        for word in words[1:]:
                nsim=find_similarity(mword,word)
                if nsim>sim:
                        sim=nsim
                        sword=[word]
                elif nsim==sim: sword.append(word)
        return sim,sword

def find_most_similars(mword,words):# get a list having word and its similarity to mword in descending order
        return sorted([ (find_similarity(mword,word),word) for word in words],reverse=True)

def map_station(st): # find the and suggest the possible station(s) from user input
        for i in blss, mlss, ylss, bblss:
                if st in i:
                        return st
        st=' '.join(st.split())
        st=st.upper()
        for i in blss, mlss, ylss, bblss:
                if st in i:
                        return st
        all_st=[i for j in  (blss, mlss, ylss, bblss) for i in j ]
        sims=find_most_similars(st,all_st)
        if sims[1][0]<=sims[0][0]//2:
                print(f"\nSorry, that doesnt match exactly\nDid you mean '{sims[0][1]}'")
        else:
                print('\nSorry, that doesnt match exactly\nDid you mean any of these?')
                for i in sims:
                        if i[0]>sims[0][0]//2:
                                print(i[1])
                        else: break
        return False

# --- ______________ --- #
# --- MAIN FUNCTIONS --- #
def metro_time(st1,st2,after=522): # to get metro arrival time
        path_time,path=find_best_path(st1,st2)
        dt=path[0]
        if dt.index(st1)<dt.index(path[2]):
                direction=1
        else:
                direction=-1
        tt=tell_metro_time(st1, dt, direction,after=after,no_times=4)
        printz(ends='+',fill='=')
        printz()
        printz('# --- METRO TIME --- #',al='c')
        printz()
        printz()
        printz(f'+> Time when you reach {st1} Metro Station : {rep(after)}',al='l')
        printz(f'+> Metro arrives at {st1} at ...',al='l')
        printz(f'                '+rep(tt[0])+', '+
               rep(tt[1])+', '+rep(tt[2])+', '+rep(tt[3]),al='l')
        printz()
        printz(ends='+',fill='=')

def trip_plan(st1,st2,after=522): # to plan trip
        path_timei,path=find_best_path(st1,st2)
        if path_timei+after>1370:
                printz(fill='-',ends='')
                print('  OOPS!')
                print(f'  Your starting time : {rep(after)}')
                print(f'  Approximate Journey time : {path_timei} min')
                print(f'\n  Time when you reach your Destinatin : {rep(after+path_timei)}\n')
                print('  Sorry but the metro stops after 11 PM\n  ....keeping in mind a time margin of 10 mins\n  ....you can not complete the journey in time')
                print('\n  Try reattempting at an earlier Time')
                return None
        dt=path[0]
        if dt.index(st1)<dt.index(path[2]):
                direction=1
        else:
                direction=-1
        tt=tell_metro_time(st1, dt, direction,after=after,no_times=1)
        found_branch=False

        if dt==blss:
                if direction!=1:
                        if path[0] in branch_stations:
                                found_branch=True

        printz(ends='+',fill='=')
        printz()
        printz('# --- TRIP PLAN --- #',al='c')
        printz()
        printz(ends='+',fill='=')
        printz()
        printz(f'{st1} +-----------------> {st2}')
        printz()
        printz(f']> Approximate Total Travel Time : {path_timei} min')
        printz(f']> Approximate Fare : {calculate_fare(path_timei)} Rs')
        printz()
        printz(fill='-')
        printz()
        printz(' + START')
        printz(' |')
        printz(f' # Time when you reach {st1} Metro Station : {rep(after)}')
        printz(f' # Metro arrives at {st1} at : {rep(tt[0])}')
        printz(' |')
        i=1
        lmat=tt[0]
        block_path=[]
        fare=0
        while i<len(path):
                e=path[i]
                if type(e)==list:
                        itct=rep(path_time(path[:i]))
                        if e.index(path[i+1])<e.index(path[i+2]):
                                direction=1
                        else:
                                direction=-1
                        pt=path_time(block_path)
                        info_sts=[]
                        if e==blss:
                                if direction==1:
                                        info_sts.append(f'>>> TRANSFER TO Blue Line towards {blss[-1]}'.upper())
                                        info_sts.append('    Time taken to transfer : 5 min')
                                        lmat+=5
                                else:
                                        if path[i-1] in branch_stations:
                                                found_branch=True
                                        else:
                                                info_sts.append(f'>>> TRANSFER TO Blue Line towards {blss[0]}'.upper())
                                                info_sts.append('    Time taken to transfer : 5 min')
                                                lmat+=5
                                
                        elif e==mlss:
                                if direction==1:
                                        info_sts.append(f'>>> TRANSFER TO Magenta Line towards {mlss[-1]}'.upper())
                                else:
                                        info_sts.append(f'>>> TRANSFER TO Magenta Line towards {mlss[0]}'.upper())
                                info_sts.append('    Time taken to transfer : 5 min')
                                lmat+=5
                        elif e==ylss:
                                if direction==1:
                                        info_sts.append(f'>>> TRANSFER TO Yellow Line towards {ylss[-1]}'.upper())
                                else:
                                        info_sts.append(f'>>> TRANSFER TO Yellow Line towards {ylss[0]}'.upper())
                                info_sts.append('    Time taken to transfer : 5 min')
                                lmat+=5
                        elif e==bblss:
                                info_sts.append('>>> TRANSFER TO Blue Line Branch towards vaishali'.upper())
                                info_sts.append('    Time taken to transfer : 5 min')
                                lmat+=5
                                
                        if found_branch:
                                pass
                        else:
                                print_path(block_path)
                                block_path=[]
                                tt=tell_metro_time(path[i+1], e, direction,after=pt+lmat,no_times=1)
                                printz(f' # Reach {path[i-1]} at {rep(pt+lmat)}')
                                printz(f' # Time taken for this Line  : {pt} min')
                                printz()
                                for info_st in info_sts:
                                        printz(info_st)
                                printz()
                                printz(f' # Reach {path[i+1]} {rep(pt+lmat)}')
                                printz(f' # Next Metro arrives at {rep(tt[0])}')
                                lmat=int(tt[0])
                                printz(' |')
                else:
                        if found_branch:
                                found_branch=False
                        else: block_path.append(e)
                i+=1
        print_path(block_path)
        printz(f' # Reach {path[i-1]} at {rep(path_time(block_path)+lmat)}')
        printz(' # Time taken for this Line : '+str(path_time(block_path)))
        
        ft=path_time(block_path)+int(lmat)
        printz(' |')
        printz(' + END')
        printz()
        printz(fill='-')
        printz()
        printz('@ --- TIME-DEPENDENT JOURNEY STAISTICS --- @',al='c')
        printz()
        printz(f' <+> Journey completed in {ft-after} min after {rep(after)}')
        printz()
        printz(ends='+',fill='=')
        
# --- __________________________ --- #
# --- FARE CALCULATION FUNCTIONS --- #
# BONUS
def calculate_fare(time): # to calculate fare
        speed=0.75 # km/min
        d=speed*time
        if d<=2: f=11
        elif d<=5: f=21
        elif d<=12: f=32
        elif d<=21: f=43
        elif d<=32: f=54
        else: f=64
        return f

# --- ________________________ --- #
# --- FILTERED INPUT FUNCTIONS --- #
def input_station(qs): # input valid stationfrom user
        st=input(qs)
        while True:
                opt=map_station(st)
                if opt : return opt
                print()
                st=input(qs)
                
def input_time(qs): # input valid time from user
        st=input(qs)
        while True:
                opt=un_rep(st)
                if opt : return opt
                print('Sorry...Invalid Time...Try Again')
                st=input(qs)
                
def get_choice(qs,choices): # input valid choice from user
        while True :
                print(qs)
                print(*choices,sep='\n')
                try:
                        ch=int(input('\nPlease enter the ch.no : '))
                        if not(0<ch<(len(choices)+1)):
                                raise Exception('Invalid choice')
                        return ch
                        
                except:
                        print('Sorry....Choice not recognized...Try Again Please\n')

# --- ________________ --- #
# --- CENTRAL FUNCTION --- #
def run_script():
        while True:
                try:
                        printz(fill='.',ends='')
                        ch=get_choice('What do you want to do?',('1. View Metro lines',
                                                                 '2. View Metro Timings',
                                                                 '3. Plan a Trip',
                                                                 '4. Exit application'))
                        printz(fill='-',ends='')
                        print()
                        if ch==4: exit()
                        if ch==1:
                                      ch=get_choice('Which metro line do you wish to view?',('1. Blue Line',
                                                                                             '2. Magenta Line',
                                                                                             '3. Yellow Line',
                                                                                             '4. Blue Line Branch towards Vaishali',
                                                                                             '5. Exit'))
                                      if ch==5: continue
                                      print('  + START')
                                      print('  |')
                                      print_path([blss,mlss,ylss,bblss][ch-1],end='')
                                      print('  + END')
                        elif ch==2:
                                print('Sure!')
                                st1=input_station('\nPlease provide the starting station : ')
                                st2=input_station('Please provide the destination station : ')
                                after=input_time(f'\nPlease provide the time when you will reach {st1} : ')
                                print()
                                metro_time(st1,st2,after=after)
                                print()
                        elif ch==3:
                                print('Sure! I would love to plan a trip for you')
                                st1=input_station('\nPlease provide the starting station : ')
                                st2=input_station('Please provide the destination station : ')
                                after=input_time(f'\nPlease provide the time when you will reach {st1} : ')
                                print()
                                trip_plan(st1,st2,after=after)
                                print()
                except:
                        print('\nXXX An erroe occured, please recheck the inputs provided\n')
run_script()
