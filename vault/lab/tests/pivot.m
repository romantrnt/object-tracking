% Full (3n x 6) pivot system. The Python routine eliminated the last 3 unknowns.
args=argv();
dirpath=args{1};
data=dlmread(fullfile(dirpath,"octave-input.csv"),",",1,0);
results=[];
for id=1:3
  raw=data(data(:,1)==id,2:end);
  n=rows(raw);
  A=zeros(3*n,6);
  b=zeros(3*n,1);
  for k=1:n
    block=3*k-2:3*k;
    A(block,1:3)=reshape(raw(k,4:12),3,3)';
    A(block,4:6)=-eye(3);
    b(block)=-raw(k,1:3)';
  endfor
  [u,s,v]=svd(A,"econ");
  x=v*(s\(u'*b));
  results=[results; id x' norm(A*x-b)*1000/sqrt(n)];
endfor
disp(version);
disp(results);
dlmwrite(fullfile(dirpath,"octave-out.csv"),results,",","precision","%.17g");
