export function getDateString(event) {
    const startDate = new Date(event.start_date);
    const endDate = new Date(event.end_date);
    const useShort =
        startDate.getDate() === endDate.getDate() &&
        startDate.getMonth() === endDate.getMonth() &&
        startDate.getFullYear() === endDate.getFullYear();

    const now = new Date();
    const options = {
        day: "2-digit",
        month: "long",
        hour: event.periodic ? undefined : "2-digit",
        minute: event.periodic ? undefined : "2-digit",
    };
    if (startDate.getFullYear() !== now.getFullYear()) {
        options.year = "numeric";
    }
    const startString = startDate
        .toLocaleDateString("ru-RU", options)
        .replace(" г.", "");
    if (useShort) {
        return (
            startString +
            " - " +
            endDate.toLocaleTimeString("ru-RU", {
                hour: "2-digit",
                minute: "2-digit",
            })
        );
    }
    if (endDate.getFullYear() !== now.getFullYear()) {
        options.year = "numeric";
    }
    const endString = endDate
        .toLocaleDateString("ru-RU", options)
        .replace(" г.", "");
    return startString + " - " + endString;
}
export function groupEventSessions(sessions, year = true) {
    const grouped = {};
    sessions.forEach((session) => {
        const day = new Date(session.start_date).toLocaleDateString("ru-RU", {
            day: "2-digit",
            month: "long",
            year: year ? "numeric" : undefined,
        });
        if (!grouped[day]) {
            grouped[day] = [];
        }
        grouped[day].push(session);
    });
    return grouped;
}
export const getSessionTimeRange = (session) => {
    const start = new Date(session.start_date);
    const end = new Date(session.end_date);
    return `${start.toLocaleTimeString("ru-RU", {
        hour: "2-digit",
        minute: "2-digit",
    })} - ${end.toLocaleTimeString("ru-RU", {
        hour: "2-digit",
        minute: "2-digit",
    })}`;
};
export const getTime = (date) =>
    new Date(date).toLocaleString("ru-RU", {
        hour: "2-digit",
        minute: "2-digit",
    });
export const getDate = (date) =>
    new Date(date).toLocaleString("ru-RU", {
        day: "2-digit",
        month: "long",
    });
