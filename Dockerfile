FROM ros:humble-ros-base

# ---- System deps: Gazebo, Nav2, TurtleBot3, build tools ----
RUN apt-get update && apt-get install -y --no-install-recommends \
    ros-humble-navigation2 \
    ros-humble-nav2-bringup \
    ros-humble-turtlebot3 \
    ros-humble-turtlebot3-msgs \
    ros-humble-turtlebot3-simulations \
    ros-humble-nav2-simple-commander \
    gazebo11 \
    ros-humble-gazebo-ros-pkgs \
    python3-pip \
    python3-colcon-common-extensions \
    && rm -rf /var/lib/apt/lists/*

# ---- Python deps ----
RUN pip3 install --no-cache-dir \
    pydantic \
    ollama

# ---- Environment (mirrors the fixes discovered during development —
#      see README "Known Issues" section for why these are required) ----
ENV TURTLEBOT3_MODEL=waffle
ENV GAZEBO_MODEL_DATABASE_URI=""
ENV GAZEBO_MODEL_PATH=/usr/share/gazebo-11/models:/opt/ros/humble/share/turtlebot3_gazebo/models
ENV OLLAMA_HOST=host.docker.internal:11434

# ---- Workspace ----
WORKDIR /mission_ws
COPY src/ /mission_ws/src/

RUN /bin/bash -c "source /opt/ros/humble/setup.bash && \
    colcon build --symlink-install"

# ---- Entrypoint sources both ROS and the workspace overlay ----
RUN echo "source /opt/ros/humble/setup.bash" >> /root/.bashrc && \
    echo "source /mission_ws/install/setup.bash" >> /root/.bashrc

CMD ["/bin/bash"]
