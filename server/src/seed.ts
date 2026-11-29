import { compare, hash } from 'bcrypt'
import { prisma } from '@/share/prisma'

function makeId(prefix: string, sequence: number) {
  return `${prefix}${String(sequence).padStart(20 - prefix.length, '0')}`
}

const adminId = makeId('user', 1)
const orgId = makeId('org', 1)
const positionId = makeId('position', 1)
const roleId = makeId('role', 1)
const loginName = process.env.ADMIN_LOGIN_NAME || 'admin'
const adminPassword = process.env.ADMIN_PASSWORD || '123456'

const systemMenuId = makeId('router', 1)
const businessMenuId = makeId('router', 2)
const menuIds = {
  org: makeId('router', 3),
  position: makeId('router', 4),
  role: makeId('router', 5),
  router: makeId('router', 6),
  user: makeId('router', 7),
  trade: makeId('router', 8),
  bonus: makeId('router', 9)
}
const routerIds = [
  systemMenuId,
  businessMenuId,
  ...Object.values(menuIds)
]

const menus = [
  {
    id: systemMenuId,
    name: '系统管理',
    path: '',
    parentId: '',
    level: 1,
    sequence: 1
  },
  {
    id: menuIds.org,
    name: '组织管理',
    path: '/auth/org',
    parentId: systemMenuId,
    level: 2,
    sequence: 1
  },
  {
    id: menuIds.position,
    name: '职位管理',
    path: '/auth/position',
    parentId: systemMenuId,
    level: 2,
    sequence: 2
  },
  {
    id: menuIds.role,
    name: '角色管理',
    path: '/auth/role',
    parentId: systemMenuId,
    level: 2,
    sequence: 3
  },
  {
    id: menuIds.router,
    name: '路由管理',
    path: '/auth/router',
    parentId: systemMenuId,
    level: 2,
    sequence: 4
  },
  {
    id: menuIds.user,
    name: '用户管理',
    path: '/auth/user',
    parentId: systemMenuId,
    level: 2,
    sequence: 5
  },
  {
    id: businessMenuId,
    name: '业务管理',
    path: '',
    parentId: '',
    level: 1,
    sequence: 2
  },
  {
    id: menuIds.trade,
    name: '交易管理',
    path: '/trade/trade-list',
    parentId: businessMenuId,
    level: 2,
    sequence: 1
  },
  {
    id: menuIds.bonus,
    name: '奖金管理',
    path: '/salary/bonus-list',
    parentId: businessMenuId,
    level: 2,
    sequence: 2
  }
]

async function main() {
  const password = await hash(adminPassword, 10)
  const now = new Date()

  await prisma.$transaction(async (tx) => {
    await tx.org.upsert({
      where: { id: orgId },
      create: {
        id: orgId,
        level: 0,
        name: '总部',
        parentId: '',
        roleIds: [roleId],
        sequence: 0,
        isDelete: 0,
        createId: adminId,
        createTime: now
      },
      update: {
        name: '总部',
        parentId: '',
        roleIds: [roleId],
        isDelete: 0,
        updateId: adminId,
        updateTime: now
      }
    })

    await tx.position.upsert({
      where: { id: positionId },
      create: {
        id: positionId,
        name: '系统管理员',
        orgId,
        roleIds: [roleId],
        isDelete: 0,
        createId: adminId,
        createTime: now
      },
      update: {
        name: '系统管理员',
        orgId,
        roleIds: [roleId],
        isDelete: 0,
        updateId: adminId,
        updateTime: now
      }
    })

    await tx.role.upsert({
      where: { id: roleId },
      create: {
        id: roleId,
        level: 0,
        name: '超级管理员',
        parentId: '',
        routerIds,
        sequence: 0,
        isDelete: 0,
        createId: adminId,
        createTime: now
      },
      update: {
        name: '超级管理员',
        parentId: '',
        routerIds,
        isDelete: 0,
        updateId: adminId,
        updateTime: now
      }
    })

    for (const menu of menus) {
      await tx.router.upsert({
        where: { id: menu.id },
        create: {
          ...menu,
          code: '',
          icon: '',
          menu: 1,
          threeMenu: 0,
          type: '4',
          isDelete: 0,
          createId: adminId,
          createTime: now
        },
        update: {
          ...menu,
          menu: 1,
          threeMenu: 0,
          type: '4',
          isDelete: 0,
          updateId: adminId,
          updateTime: now
        }
      })
    }

    await tx.user.upsert({
      where: { loginName },
      create: {
        id: adminId,
        avatar: '',
        gender: '',
        loginName,
        name: '管理员',
        orgId,
        password,
        phone: '13800000000',
        positionId,
        roleId,
        roleIds: [roleId],
        createId: adminId,
        createTime: now
      },
      update: {
        name: '管理员',
        orgId,
        password,
        positionId,
        roleId,
        roleIds: [roleId],
        updateId: adminId,
        updateTime: now
      }
    })
  })

  const admin = await prisma.user.findUnique({
    where: { loginName },
    select: {
      id: true,
      loginName: true,
      name: true,
      password: true,
      roleId: true,
      orgId: true,
      positionId: true
    }
  })

  if (!admin || !(await compare(adminPassword, admin.password))) {
    throw new Error(`管理员 ${loginName} 密码校验失败`)
  }

  console.log(
    JSON.stringify(
      {
        id: admin.id,
        loginName: admin.loginName,
        name: admin.name,
        roleId: admin.roleId,
        orgId: admin.orgId,
        positionId: admin.positionId,
        menuCount: menus.length
      },
      null,
      2
    )
  )
}

main()
  .catch((error) => {
    console.error(error)
    process.exitCode = 1
  })
  .finally(async () => {
    await prisma.$disconnect()
  })
