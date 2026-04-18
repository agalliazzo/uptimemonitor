containers=$(docker ps | grep uptime-worker | cut -d ' ' -f 1)
for container in $containers;
do
  echo Stopping $container
  docker stop $container
  echo Removing $container
  docker rm $container
done
