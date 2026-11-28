# re3-liberty-plus 인수인계

2026년 11월 28일 기준

## 현재 실행본

- 작업 폴더는 `C:\Users\tmtms\Desktop\re3-liberty-plus`이다. 이 폴더에는 루트 `.git`이 없으며 `vendor/librw`만 별도 Git 체크아웃이다.
- GTA III 원본 설치 경로는 `C:\Program Files\Rockstar Games\Grand Theft Auto III`이다. 원본 설치에서 게임 에셋을 가져와 `build/play`에 준비했다. 기존 바로가기와 실행 안내는 [`build/play/re3.exe`](build/play/re3.exe)를 가리킨다.
- 기본 실행본은 Windows x64 Release다. 실행 파일 옆의 DXVK 3.2 x64 `d3d9.dll`을 통해 Vulkan을 사용하며, 시작 로그에서 RTX 4060 Laptop GPU와 1920×1080 백 버퍼를 확인했다. [DXVK 3.2 릴리스](https://github.com/doitsujin/dxvk/releases/tag/v3.2)
- [`build/play/re3.ini`](build/play/re3.ini)의 현재 설정은 `Language=8`, `Windowed=1`, `Width=1920`, `Height=1080`, `VSync=1`, `FrameLimiter=0`이다. 선택한 창 크기가 모니터 해상도와 일치하면 테두리 없이 열린다.
- 이전 안내의 `build/play-vulkan/re3.exe`도 같은 빌드로 갱신했다. 두 실행 폴더 모두 Vulkan을 사용한다. 에셋과 저장 데이터는 공유하며 `re3.ini`는 폴더별로 따로 있다.
- 사용자는 컴퓨터 유즈를 사용하지 말라고 요청했다. 이번 작업에서는 파일·빌드 명령과 게임 엔진 내부 테스트만 사용했다.

## 구현한 내용

| 영역 | 현재 상태와 코드 위치 |
| --- | --- |
| 한국어 선택 | `LANGUAGE_KOREAN=8`. 설정의 언어 목록에서 **한국어**를 선택하면 GXT를 다시 읽고 INI에 저장한다. [Frontend.h](src/core/Frontend.h), [re3.cpp](src/core/re3.cpp), [Text.cpp](src/text/Text.cpp) |
| 직접 번역 | [korean.tsv](utils/gxt/korean.tsv)가 수정 원본이다. 메뉴, 자막, 임무 안내, 차량·지명, 통계, 크레딧까지 다룬다. 캐릭터 대사는 인물의 말투와 원문의 욕설을 살려 의역하고, 시스템 임무 지시문은 “차량을 구하시오.” 같은 격식체를 사용한다. 사용자 요청에 따라 외부 번역 서비스는 사용하지 않았다. |
| GXT 빌드 | [build_korean.py](utils/gxt/build_korean.py)가 미국 영어와 영국 영어의 키를 합쳐 한국어 선택 항목까지 총 2,702개 값을 확인한다. 키 누락·중복, 글자 범위, 색상·숫자·버튼 토큰 순서와 GXT 왕복을 검사한다. 기호·키캡 등 47개는 원래 값과 같다. 결과는 [korean.gxt](gamefiles/TEXT/korean.gxt)이다. |
| 한글 글꼴 | Nanum Gothic Bold의 4096×4096 아틀라스에 완성형 한글 11,172자를 넣었다. 글리프는 정사각형으로 그리고 화면 픽셀에 맞춰 흐림과 세로 늘어남을 줄였다. [Font.cpp](src/renderer/Font.cpp), [글꼴 아틀라스](gamefiles/models/fonts_korean.png), [OFL](gamefiles/models/fonts_korean_OFL.txt) |
| Esc 메뉴 | 일시정지 첫 화면을 어두운 패널과 고대비 선택 표시로 바꿨다. 글자 배치 중 게임 화면의 깊이 테스트·깊이 쓰기 영향으로 글자가 가려질 수 있던 경로를 수정했다. 저장 날짜, 통계 비율 표시, 기본 스킨 이름도 한글과 맞게 처리했다. [Frontend.cpp](src/core/Frontend.cpp), [MenuScreensCustom.cpp](src/core/MenuScreensCustom.cpp), [Sprite2d.cpp](src/renderer/Sprite2d.cpp), [PCSave.cpp](src/save/PCSave.cpp) |
| 물리와 FPS | 기존 포크의 고정 30Hz 물리 스텝과 렌더 보간을 유지했다. 프레임 제한을 메뉴에서 켜면 고정 스텝 빌드는 60 FPS를 목표로 한다. 현재 실행본은 제한을 끈 상태다. [main.cpp](src/core/main.cpp), [skeleton.cpp](src/skel/skeleton.cpp), [물리 테스트 README](tests/README.md) |
| 마우스 버벅임 | Windows D3D9 경로는 상대 마우스 입력을 화면 프레임마다 읽고, 누적값을 물리 틱에서 한 번 소비한다. 일반 도보 3인칭에서는 새 마우스 회전을 카메라와 캐릭터의 렌더 자세에 미리 반영한다. 카메라 전환·스크립트·충돌 조건을 확인하며, 시뮬레이션 자세는 렌더 후 복원한다. 창 가장자리 근처에서만 커서를 중앙으로 돌린다. [Pad.cpp](src/core/Pad.cpp), [Cam.cpp](src/core/Cam.cpp), [FixedRender.cpp](src/core/FixedRender.cpp), [win.cpp](src/skel/win/win.cpp) |

## 다시 빌드하고 배치하는 법

게임과 별도 테스트 빌드는 Visual Studio 2022와 CMake로 구성했다. 현재 `vendor/librw`는 포크의 고정 리비전 `5501c4fdc7425ff926be59369a13593bb6c81b54`를 사용한다. 기존 빌드 디렉터리가 있으면 구성 단계 없이 다시 빌드할 수 있다.

```powershell
python utils/gxt/build_korean.py
cmake --build build/game --config Release --parallel 8
Copy-Item build/game/src/Release/re3.exe build/play/re3.exe -Force
Copy-Item build/game/src/Release/re3.exe build/play-vulkan/re3.exe -Force
Copy-Item gamefiles/TEXT/korean.gxt build/play/TEXT/korean.gxt -Force
Copy-Item gamefiles/models/fonts_korean.png build/play/models/fonts_korean.png -Force
ctest --test-dir build/tests -C Release --output-on-failure
```

새로 구성해야 할 때의 게임 빌드 명령이다.

```powershell
cmake -S . -B build/game -G 'Visual Studio 17 2022' -A x64 -DLIBRW_PLATFORM=D3D9 -DBUILD_TESTING=ON -DRE3_BDD_TESTS=OFF "-DOPENAL_INCLUDE_DIR=$PWD/vendor/openal-soft/include" "-DOPENAL_LIBRARY=$PWD/vendor/openal-soft/libs/Win64/OpenAL32.lib" "-Dmpg123_INCLUDE_DIR=$PWD/vendor/mpg123/include" "-Dmpg123_LIBRARIES=$PWD/vendor/mpg123/lib/Win64/libmpg123-0.lib"
python -m pip install -r tests/requirements.txt
cmake -S . -B build/tests -G 'Visual Studio 17 2022' -A x64 -DRE3_BUILD_GAME=OFF -DRE3_BDD_TESTS=ON "-DPython3_EXECUTABLE=$((Get-Command python).Source)"
cmake --build build/tests --config Release --parallel 8
```

글꼴 아틀라스를 수정할 때만 `python utils/gxt/build_korean.py --font build/NanumGothic-Bold.ttf`를 실행한다. 아틀라스의 크기와 셀 크기는 Python 생성기와 C++ 렌더러에서 일치해야 한다. 게임 파일을 새로 준비할 때는 [프로젝트 README의 Installation](README.md#installation)에 따라 사용자 소유 GTA III 에셋 위에 프로젝트의 `gamefiles`와 x64 오디오 DLL 두 개를 배치한다. Vulkan 실행 폴더에는 DXVK 3.2의 x64 `d3d9.dll`과 라이선스가 필요하다.

## 검증 결과와 남은 확인

- 최종 [Vulkan 시작 로그](build/play/re3_d3d9.log)에서 `re3.exe`, DXVK 3.2, 1920×1080을 확인했다. CTest 대상 4개가 통과했다.
- [일시정지 메뉴](build/pause-vulkan-recheck-10.png), [설정](build/pause-vulkan-recheck-22.png), [그래픽 설정](build/pause-vulkan-recheck-34.png), [임무 정보](build/pause-vulkan-recheck-46.png)는 1080p에서 게임 엔진 프레임을 저장해 확인했다.
- 이전 10초 초반 플레이 테스트에서 Vulkan은 평균 164.1 FPS, 기본 Direct3D 9 경로는 평균 100.9 FPS를 기록했다. 이 수치는 이 PC의 해당 구간에 한정된다. [Vulkan 기록](build/pause-vulkan-recheck-fps.txt), [Direct3D 9 기록](build/pause-native-recheck-fps.txt)
- 마우스 수정 후 게임 엔진 내부에서 전진과 일정한 상대 마우스 이동을 넣어 확인했다. 회전이 적용된 116프레임 중 95프레임은 물리 틱 사이였고, 해당 구간의 화면상 회전 간격은 일정했다. 계측용 코드는 최종 실행본에서 제거했다. [회전 샘플](build/mouse-render-probe.tsv), [같은 실행의 FPS 기록](build/pause-mouse-2-fps.txt)
- 마우스 수정 후 사용자의 실제 입력 체감은 아직 확인되지 않았다. 문제가 다시 나타나면 일반 도보 3인칭에서 빠른 좌우 회전, 벽 가까이 회전, Esc 복귀 직후를 우선 재현하라. 위 테스트는 긴 플레이 전반의 프레임 안정성이나 전체 자막 화면을 점검한 결과까지 포함하지 않는다.
