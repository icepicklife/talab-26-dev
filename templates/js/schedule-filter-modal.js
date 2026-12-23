function schedule_filter_add_time_handler(id) {
    let parent = $("#schedule-filter-modal .time-group")
    let clone = $(`#time-row-${id}`).clone()

    clone.css("grid-row", `${id + 1} / ${id + 2}`)
    clone.css("grid-column", "2 / 3")
    clone.attr("id", `time-row-${id + 1}`)

    clone.find(`[for="start_time-${id}"]`)
        .attr("for", `start_time-${id + 1}`)
    clone.find(`#start_time-${id}`)
        .attr("name", `start_time-${id + 1}`)
        .attr("id", `start_time-${id + 1}`)

    clone.find(`[for="end_time-${id}"]`)
        .attr("for", `end_time-${id + 1}`)
    clone.find(`#end_time-${id}`)
        .attr("name", `end_time-${id + 1}`)
        .attr("id", `end_time-${id + 1}`)

    clone.find(`#add_time-${id}`)
        .attr("id", `add_time-${id + 1}`)
        .removeAttr("onclick")
        .attr("onclick", `schedule_filter_add_time_handler(${id + 1})`)

    clone.appendTo(parent)
}