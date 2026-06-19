(define (domain smart_energy_domain)

  (:requirements :strips :typing)

  (:types
    waypoint
  )

  (:predicates
    (robot_at ?w - waypoint)
    (visited ?w - waypoint)
    (unvisited ?w - waypoint)

    (critical_energy ?w - waypoint)
    (high_energy ?w - waypoint)
    (normal_energy ?w - waypoint)

    (critical_done)
    (high_done)
  )

  (:action handle_critical
    :parameters (?w - waypoint)
    :precondition (and
      (critical_energy ?w)
      (unvisited ?w)
    )
    :effect (and
      (visited ?w)
      (normal_energy ?w)
      (critical_done)
      (not (critical_energy ?w))
      (not (unvisited ?w))
      (robot_at ?w)
    )
  )

  (:action handle_high
    :parameters (?w - waypoint)
    :precondition (and
      (critical_done)
      (high_energy ?w)
      (unvisited ?w)
    )
    :effect (and
      (visited ?w)
      (normal_energy ?w)
      (high_done)
      (not (high_energy ?w))
      (not (unvisited ?w))
      (robot_at ?w)
    )
  )

  (:action inspect_normal
    :parameters (?w - waypoint)
    :precondition (and
      (critical_done)
      (high_done)
      (unvisited ?w)
    )
    :effect (and
      (visited ?w)
      (normal_energy ?w)
      (not (unvisited ?w))
      (robot_at ?w)
    )
  )
)
