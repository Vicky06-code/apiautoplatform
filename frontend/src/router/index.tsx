import { createBrowserRouter, Navigate } from 'react-router-dom';

import BasicLayout from '../layouts/BasicLayout';
import ApiDebug from '../pages/ApiDebug';
import ApiList from '../pages/ApiList';
import CaseList from '../pages/CaseList';
import CollectionList from '../pages/CollectionList';
import Dashboard from '../pages/Dashboard';
import EnvironmentList from '../pages/EnvironmentList';
import HookList from '../pages/HookList';
import QueueList from '../pages/QueueList';
import ScheduleList from '../pages/ScheduleList';
import ProjectList from '../pages/ProjectList';
import ReportList from '../pages/ReportList';

export const router = createBrowserRouter([
  {
    path: '/',
    element: <BasicLayout />,
    children: [
      { index: true, element: <Navigate to="/dashboard" replace /> },
      { path: 'dashboard', element: <Dashboard /> },
      { path: 'projects', element: <ProjectList /> },
      { path: 'apis', element: <ApiList /> },
      { path: 'apis/debug', element: <ApiDebug /> },
      { path: 'cases', element: <CaseList /> },
      { path: 'collections', element: <CollectionList /> },
      { path: 'reports', element: <ReportList /> },
      { path: 'environments', element: <EnvironmentList /> },
      { path: 'hooks', element: <HookList /> },
      { path: 'schedules', element: <ScheduleList /> },
      { path: 'queues', element: <QueueList /> },
    ],
  },
]);
