(define (problem smart_energy_problem)
  (:domain smart_energy_domain)

  (:objects
    lounge kitchen bathroom office bedroom - waypoint
  )

  (:init
    (robot_at lounge)

    (unvisited lounge)
    (unvisited kitchen)
    (unvisited bathroom)
    (unvisited office)
    (unvisited bedroom)

    ;; Example startup condition:
    ;; bedroom has critical energy consumption
    ;; office has high energy consumption
    (critical_energy bedroom)
    (high_energy office)

    ;; Other rooms are initially normal
    (normal_energy lounge)
    (normal_energy kitchen)
    (normal_energy bathroom)
  )

  (:goal
    (and
      (visited lounge)
      (visited kitchen)
      (visited bathroom)
      (visited office)
      (visited bedroom)
      (critical_done)
      (high_done)
    )
  )
)
